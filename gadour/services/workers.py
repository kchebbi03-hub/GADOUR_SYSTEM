"""Services de sessions workers : normalisation des statuts et enregistrement des connexions admin."""
from gadour.db import get_conn, now_local_str


def normalize_session_status(raw_val) -> str:
    """Ramène une valeur libre (ex: 'Connecté', 'online', '1') à 'CONNECTÉ' ou 'DÉCONNECTÉ'."""
    s = "" if raw_val is None else str(raw_val).strip().lower()
    if any(
        tok in s
        for tok in (
            "connecté",
            "connecte",
            "connected",
            "online",
            "actif",
            "active",
            "login",
            "se connecter",
        )
    ) and not any(neg in s for neg in ("déconnect", "deconnect", "disconn", "offline", "logout", "quitter")):
        return "CONNECTÉ"
    if s in ("1", "true"):
        return "CONNECTÉ"
    return "DÉCONNECTÉ"


def record_worker_auth_event(worker_id: str, worker_nom: str, workstation: str, event_type: str) -> None:
    """Enregistre une connexion ou met à jour la session existante au logout."""
    wid = str(worker_id).strip().upper()
    wnom = str(worker_nom).strip()
    ws = str(workstation).strip()
    st_clean = normalize_session_status(event_type)
    ts_now = now_local_str()

    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS workers_accounts (
            worker_id TEXT PRIMARY KEY,
            nom TEXT NOT NULL,
            passe TEXT NOT NULL,
            workstation TEXT NOT NULL,
            statut TEXT NOT NULL DEFAULT 'DÉCONNECTÉ'
        )
        """
    )
    cur.execute("PRAGMA table_info(workers_accounts)")
    w_cols = [r[1] for r in cur.fetchall()]
    if "statut" not in w_cols:
        cur.execute("ALTER TABLE workers_accounts ADD COLUMN statut TEXT NOT NULL DEFAULT 'DÉCONNECTÉ'")

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS worker_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            worker_id TEXT NOT NULL,
            worker_nom TEXT NOT NULL,
            workstation TEXT NOT NULL,
            statut TEXT NOT NULL DEFAULT 'CONNECTÉ',
            login_at TEXT NOT NULL,
            logout_at TEXT
        )
        """
    )

    cur.execute(
        """
        INSERT INTO workers_accounts (worker_id, nom, passe, workstation, statut)
        VALUES (?, ?, 'pass', ?, ?)
        ON CONFLICT(worker_id) DO UPDATE SET
            nom = COALESCE(NULLIF(?, ''), workers_accounts.nom),
            workstation = COALESCE(NULLIF(?, ''), workers_accounts.workstation),
            statut = ?
        """,
        (wid, wnom, ws, st_clean, wnom, ws, st_clean),
    )

    if st_clean == "CONNECTÉ":
        cur.execute(
            """
            INSERT INTO worker_sessions (worker_id, worker_nom, workstation, statut, login_at, logout_at)
            VALUES (?, ?, ?, 'CONNECTÉ', ?, NULL)
            """,
            (wid, wnom, ws, ts_now),
        )
    else:
        cur.execute(
            """
            SELECT session_id FROM worker_sessions
            WHERE UPPER(TRIM(worker_id)) = ? AND logout_at IS NULL
            ORDER BY session_id DESC LIMIT 1
            """,
            (wid,),
        )
        target_s = cur.fetchone()
        if target_s is not None:
            cur.execute(
                """
                UPDATE worker_sessions
                SET statut = 'DÉCONNECTÉ', logout_at = ?
                WHERE session_id = ?
                """,
                (ts_now, target_s[0]),
            )
        else:
            cur.execute(
                """
                SELECT session_id FROM worker_sessions
                WHERE UPPER(TRIM(worker_id)) = ?
                ORDER BY session_id DESC LIMIT 1
                """,
                (wid,),
            )
            last_s = cur.fetchone()
            if last_s is not None:
                cur.execute(
                    """
                    UPDATE worker_sessions
                    SET statut = 'DÉCONNECTÉ', logout_at = ?
                    WHERE session_id = ?
                    """,
                    (ts_now, last_s[0]),
                )

    conn.commit()
    conn.close()
