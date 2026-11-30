"""Services outils : unités par référence unique, commandes, stock et notifications peer-to-peer."""
import sqlite3

from gadour.db import exec_sql, get_conn, now_local_str


def init_tool_units_table(conn: sqlite3.Connection | None = None) -> None:
    """Crée la table tool_units et synchronise les unités manquantes depuis tools_catalog."""
    own_conn = conn is None
    db = conn or get_conn()
    cur = db.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tool_units (
            unit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            tool_id INTEGER NOT NULL,
            unit_code TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'AVAILABLE',
            holder_worker_id TEXT,
            holder_name TEXT,
            holder_workstation TEXT,
            updated_at TEXT,
            FOREIGN KEY (tool_id) REFERENCES tools_catalog(tool_id)
        )
        """
    )

    tools = cur.execute("SELECT tool_id, nom, reference, quantite FROM tools_catalog").fetchall()
    ts_now = now_local_str()

    for t in tools:
        tid = int(t["tool_id"])
        base_ref = str(t["reference"] or f"TOOL-{tid}").strip().upper()
        target_avail = max(0, int(t["quantite"] or 0))

        avail_rows = cur.execute(
            """
            SELECT unit_id FROM tool_units
            WHERE tool_id = ? AND status = 'AVAILABLE'
            ORDER BY unit_id ASC
            """,
            (tid,),
        ).fetchall()
        cur_avail = len(avail_rows)

        if cur_avail < target_avail:
            existing_codes = {
                r["unit_code"]
                for r in cur.execute("SELECT unit_code FROM tool_units WHERE tool_id = ?", (tid,)).fetchall()
            }
            seq = len(existing_codes) + 1
            for _ in range(target_avail - cur_avail):
                code = f"{base_ref}-{seq:02d}"
                while code in existing_codes:
                    seq += 1
                    code = f"{base_ref}-{seq:02d}"
                existing_codes.add(code)
                cur.execute(
                    """
                    INSERT OR IGNORE INTO tool_units
                        (tool_id, unit_code, status, holder_worker_id, holder_name, holder_workstation, updated_at)
                    VALUES (?, ?, 'AVAILABLE', NULL, NULL, NULL, ?)
                    """,
                    (tid, code, ts_now),
                )
                seq += 1

        elif cur_avail > target_avail:
            excess = cur_avail - target_avail
            for row_u in avail_rows[-excess:]:
                cur.execute("DELETE FROM tool_units WHERE unit_id = ?", (row_u["unit_id"],))

    db.commit()
    if own_conn:
        db.close()


def init_peer_requests_table(conn: sqlite3.Connection | None = None) -> None:
    """Crée la table des notifications/confirmations d'outils entre workers."""
    own_conn = conn is None
    db = conn or get_conn()
    cur = db.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tool_peer_requests (
            peer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            tool_id INTEGER NOT NULL,
            tool_name TEXT NOT NULL,
            unit_code TEXT NOT NULL,
            requester_worker_id TEXT,
            requester_name TEXT NOT NULL,
            requester_workstation TEXT NOT NULL,
            holder_worker_id TEXT,
            holder_name TEXT NOT NULL,
            holder_workstation TEXT,
            status TEXT NOT NULL DEFAULT 'PENDING_CONFIRM',
            created_at TEXT NOT NULL,
            responded_at TEXT
        )
        """
    )
    db.commit()
    if own_conn:
        db.close()


def insert_tool_request_and_decrement(
    op_name: str,
    ws_name: str,
    tool_name: str,
    qty_val: int,
    prio_val: str,
    st_val: str,
    worker_id: str | None = None,
) -> None:
    """Insère une commande, assigne les références uniques disponibles au worker et met à jour le stock."""
    q_req = max(1, int(qty_val))
    ts_now = now_local_str()
    a_val = ts_now if st_val == "Assigned" else None
    clean_tool = str(tool_name).strip()
    clean_op = str(op_name).strip()
    clean_ws = str(ws_name).strip()
    clean_wid = str(worker_id).strip().upper() if worker_id else None

    conn = get_conn()
    cur = conn.cursor()
    init_tool_units_table(conn)

    cur.execute(
        """
        INSERT INTO tool_requests
            (operator_name, workstation, tool_requested, quantity, priority, status, assigned_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (clean_op, clean_ws, clean_tool, q_req, prio_val, st_val, a_val),
    )

    tool_row = cur.execute(
        """
        SELECT tool_id, quantite FROM tools_catalog
        WHERE LOWER(TRIM(nom)) = LOWER(TRIM(?))
           OR LOWER(TRIM(reference)) = LOWER(TRIM(?))
           OR LOWER(TRIM(nom || ' (' || reference || ')')) = LOWER(TRIM(?))
        LIMIT 1
        """,
        (clean_tool, clean_tool, clean_tool),
    ).fetchone()

    print(
        "[GADOUR_REQ]",
        "op=", clean_op,
        "| ws=", clean_ws,
        "| tool=", repr(clean_tool),
        "| qty=", q_req,
        "| matched_tid=", (int(tool_row["tool_id"]) if tool_row else None),
        "| old_qte=", (int(tool_row["quantite"]) if tool_row else None),
    )

    if tool_row is not None:
        tid = int(tool_row["tool_id"])
        avail_units = cur.execute(
            """
            SELECT unit_id FROM tool_units
            WHERE tool_id = ? AND status = 'AVAILABLE'
            ORDER BY unit_id ASC
            LIMIT ?
            """,
            (tid, q_req),
        ).fetchall()

        for u in avail_units:
            cur.execute(
                """
                UPDATE tool_units
                SET status = 'WITH_WORKER',
                    holder_worker_id = ?,
                    holder_name = ?,
                    holder_workstation = ?,
                    updated_at = ?
                WHERE unit_id = ?
                """,
                (clean_wid, clean_op, clean_ws, ts_now, u["unit_id"]),
            )

        remaining_avail = cur.execute(
            "SELECT COUNT(*) AS cnt FROM tool_units WHERE tool_id = ? AND status = 'AVAILABLE'",
            (tid,),
        ).fetchone()["cnt"]

        dispo_txt = "Disponible" if int(remaining_avail) > 0 else "Non disponible"
        cur.execute(
            """
            UPDATE tools_catalog
            SET quantite = ?, disponibilite = ?
            WHERE tool_id = ?
            """,
            (int(remaining_avail), dispo_txt, tid),
        )

    conn.commit()
    conn.close()


def create_peer_tool_alerts(
    tool_name: str,
    requester_name: str,
    requester_workstation: str,
    requester_worker_id: str | None = None,
) -> int:
    """Envoie une notification aux workers détenant l'outil quand le stock est à 0."""
    conn = get_conn()
    cur = conn.cursor()
    init_tool_units_table(conn)
    init_peer_requests_table(conn)

    clean_tool = str(tool_name).strip()
    tool_row = cur.execute(
        """
        SELECT tool_id, nom FROM tools_catalog
        WHERE LOWER(TRIM(nom)) = LOWER(TRIM(?))
           OR LOWER(TRIM(reference)) = LOWER(TRIM(?))
        LIMIT 1
        """,
        (clean_tool, clean_tool),
    ).fetchone()

    if tool_row is None:
        print("[GADOUR_PEER] tool not found:", repr(clean_tool))
        conn.commit()
        conn.close()
        return 0

    tid = int(tool_row["tool_id"])
    real_name = str(tool_row["nom"])

    holders = cur.execute(
        """
        SELECT unit_code, holder_worker_id, holder_name, holder_workstation
        FROM tool_units
        WHERE tool_id = ?
          AND status = 'WITH_WORKER'
          AND holder_name IS NOT NULL
          AND TRIM(holder_name) != ''
        ORDER BY unit_id ASC
        """,
        (tid,),
    ).fetchall()

    ts_now = now_local_str()
    created = 0
    req_name_clean = str(requester_name).strip().lower()
    req_wid_clean = str(requester_worker_id).strip().upper() if requester_worker_id else ""

    for h in holders:
        h_name = str(h["holder_name"]).strip()
        h_wid = str(h["holder_worker_id"] or "").strip().upper()
        if h_name.lower() == req_name_clean or (req_wid_clean and h_wid == req_wid_clean):
            continue
        cur.execute(
            """
            INSERT INTO tool_peer_requests
                (tool_id, tool_name, unit_code, requester_worker_id, requester_name, requester_workstation,
                 holder_worker_id, holder_name, holder_workstation, status, created_at, responded_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING_CONFIRM', ?, NULL)
            """,
            (
                tid,
                real_name,
                str(h["unit_code"]),
                requester_worker_id,
                str(requester_name).strip(),
                str(requester_workstation).strip(),
                h["holder_worker_id"],
                h_name,
                h["holder_workstation"],
                ts_now,
            ),
        )
        created += 1

    print(
        "[GADOUR_PEER]",
        "tool=", real_name,
        "| tid=", tid,
        "| requester=", requester_name,
        "| holders_found=", len(holders),
        "| created=", created,
    )

    conn.commit()
    conn.close()
    return created


def respond_peer_tool_alert(peer_id: int, new_status: str) -> None:
    """Met à jour la réponse d'un détenteur ('STILL_USING' ou 'FINISHED')."""
    up = str(new_status).strip().upper()
    st_clean = "FINISHED" if up == "FINISHED" else "STILL_USING"
    exec_sql(
        """
        UPDATE tool_peer_requests
        SET status = ?, responded_at = ?
        WHERE peer_id = ?
        """,
        (st_clean, now_local_str(), int(peer_id)),
    )