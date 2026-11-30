"""Suivi des sessions worker côté kiosk : tables spécifiques, connexion/déconnexion et watcher live."""
import sqlite3

import streamlit as st

from gadour.config import WORKERS_ACCOUNTS_SEED
from gadour.db import exec_sql, get_conn, load_df, now_local_str


def init_worker_tables() -> None:
    """Crée/complète les tables utilisées par le kiosk (colonnes is_online, force_logout, last_seen...)."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS workers_accounts (
            worker_id TEXT PRIMARY KEY,
            nom TEXT NOT NULL,
            passe TEXT NOT NULL,
            workstation TEXT NOT NULL,
            statut TEXT NOT NULL DEFAULT 'DÉCONNECTÉ',
            is_online INTEGER NOT NULL DEFAULT 0,
            force_logout INTEGER NOT NULL DEFAULT 0,
            last_seen TEXT
        )
        """
    )
    for col_def in [
        "ALTER TABLE workers_accounts ADD COLUMN statut TEXT NOT NULL DEFAULT 'DÉCONNECTÉ'",
        "ALTER TABLE workers_accounts ADD COLUMN is_online INTEGER NOT NULL DEFAULT 0",
        "ALTER TABLE workers_accounts ADD COLUMN force_logout INTEGER NOT NULL DEFAULT 0",
        "ALTER TABLE workers_accounts ADD COLUMN last_seen TEXT",
    ]:
        try:
            cur.execute(col_def)
        except sqlite3.OperationalError:
            pass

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

    cur.executemany(
        """
        INSERT OR IGNORE INTO workers_accounts (worker_id, nom, passe, workstation, statut)
        VALUES (?, ?, ?, ?, ?)
        """,
        WORKERS_ACCOUNTS_SEED,
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tools_catalog (
            tool_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            reference TEXT NOT NULL UNIQUE,
            quantite INTEGER NOT NULL DEFAULT 1,
            disponibilite TEXT NOT NULL CHECK(disponibilite IN ('Disponible', 'Non disponible')),
            temps_estime TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tool_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operator_name TEXT NOT NULL,
            workstation TEXT NOT NULL,
            tool_requested TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            priority TEXT NOT NULL DEFAULT 'Normal',
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            assigned_at TEXT,
            completed_at TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS maintenance_tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id TEXT NOT NULL,
            workstation TEXT NOT NULL,
            error_code TEXT,
            symptoms TEXT,
            failure_description TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'High',
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()

def record_worker_session(
    worker_id: str,
    worker_nom: str,
    workstation: str,
    status_val: str,
    log_event: bool = True,
    session_id: int | None = None,
) -> int | None:
    """Met à jour le compte et les sessions worker proprement (sans doublon au refresh)."""
    wid = str(worker_id).strip().upper()
    wnom = str(worker_nom).strip()
    ws = str(workstation).strip()
    is_conn = str(status_val).strip().upper() in ("CONNECTÉ", "CONNECTE", "ONLINE", "1", "TRUE")
    st_clean = "CONNECTÉ" if is_conn else "DÉCONNECTÉ"
    online_flag = 1 if is_conn else 0
    ts_now = now_local_str()

    conn = get_conn()
    cur = conn.cursor()

    if not wnom:
        cur.execute("SELECT nom FROM workers_accounts WHERE UPPER(TRIM(worker_id)) = ?", (wid,))
        r_nom = cur.fetchone()
        wnom = str(r_nom["nom"]) if r_nom else wid

    cur.execute(
        """
        UPDATE workers_accounts
        SET statut = ?,
            is_online = ?,
            force_logout = 0,
            workstation = COALESCE(NULLIF(?, ''), workstation),
            last_seen = ?
        WHERE UPPER(TRIM(worker_id)) = ?
        """,
        (st_clean, online_flag, ws, ts_now, wid),
    )

    active_sid = session_id

    if is_conn:
        # 1) Si session_id déjà connu en mémoire, on la met à jour
        if active_sid is not None:
            cur.execute(
                """
                UPDATE worker_sessions
                SET worker_nom = ?, workstation = ?, statut = 'CONNECTÉ', logout_at = NULL
                WHERE session_id = ?
                """,
                (wnom, ws, int(active_sid)),
            )
        else:
            # 2) Sinon (ex: après F5 / refresh), on réutilise la session ouverte existante au lieu d'en créer une nouvelle
            cur.execute(
                """
                SELECT session_id FROM worker_sessions
                WHERE UPPER(TRIM(worker_id)) = ? AND logout_at IS NULL
                ORDER BY session_id DESC LIMIT 1
                """,
                (wid,),
            )
            existing_open = cur.fetchone()
            if existing_open is not None:
                active_sid = int(existing_open["session_id"])
                cur.execute(
                    """
                    UPDATE worker_sessions
                    SET worker_nom = ?, workstation = ?, statut = 'CONNECTÉ'
                    WHERE session_id = ?
                    """,
                    (wnom, ws, active_sid),
                )
            elif log_event:
                cur.execute(
                    """
                    INSERT INTO worker_sessions (worker_id, worker_nom, workstation, statut, login_at, logout_at)
                    VALUES (?, ?, ?, 'CONNECTÉ', ?, NULL)
                    """,
                    (wid, wnom, ws, ts_now),
                )
                active_sid = int(cur.lastrowid)

        # Nettoyer d'éventuelles anciennes sessions fantômes ouvertes pour ce même worker
        if active_sid is not None:
            cur.execute(
                """
                UPDATE worker_sessions
                SET statut = 'DÉCONNECTÉ', logout_at = ?
                WHERE UPPER(TRIM(worker_id)) = ? AND logout_at IS NULL AND session_id != ?
                """,
                (ts_now, wid, int(active_sid)),
            )
    else:
        # À la déconnexion (Quitter / force_logout), fermer TOUTES les sessions ouvertes de ce worker
        cur.execute(
            """
            UPDATE worker_sessions
            SET statut = 'DÉCONNECTÉ', logout_at = ?
            WHERE UPPER(TRIM(worker_id)) = ? AND logout_at IS NULL
            """,
            (ts_now, wid),
        )
        active_sid = None

    conn.commit()
    conn.close()
    return active_sid
def mark_worker_online(worker_id: str, worker_nom: str, workstation: str, log_event: bool = True) -> None:
    """Passe le worker en CONNECTÉ et mémorise l'id de session dans st.session_state."""
    sid = record_worker_session(
        worker_id,
        worker_nom,
        workstation,
        "CONNECTÉ",
        log_event=log_event,
        session_id=st.session_state.get("wk_session_id"),
    )
    if sid is not None:
        st.session_state["wk_session_id"] = sid


def mark_worker_offline(worker_id: str, worker_nom: str, workstation: str, log_event: bool = True) -> None:
    """Passe le worker en DÉCONNECTÉ et oublie l'id de session."""
    record_worker_session(
        worker_id,
        worker_nom,
        workstation,
        "DÉCONNECTÉ",
        log_event=log_event,
        session_id=st.session_state.get("wk_session_id"),
    )
    st.session_state.pop("wk_session_id", None)


def clear_worker_session_ui() -> None:
    """Réinitialise l'état UI de la session worker et revient à la page principale."""
    st.session_state.pop("logged_worker", None)
    st.session_state.pop("wk_pending_unavail", None)
    st.session_state.pop("wk_just_logged_in", None)
    st.session_state.pop("wk_session_id", None)
    st.session_state["active_view"] = "main"
    st.query_params.clear()

@st.fragment(run_every=3)
def watch_worker_session(worker_id: str, worker_nom: str, workstation: str) -> None:
    """Toutes les 3 s : applique un force_logout éventuel et maintient la session ouverte."""
    if st.session_state.get("wk_just_logged_in"):
        st.session_state["wk_just_logged_in"] = False
        return

    row_chk = load_df(
        "SELECT is_online, force_logout FROM workers_accounts WHERE UPPER(TRIM(worker_id)) = UPPER(TRIM(?))",
        (worker_id,),
    )
    if row_chk.empty:
        return

    is_forced = int(row_chk.iloc[0]["force_logout"] or 0) == 1
    if is_forced:
        mark_worker_offline(worker_id, worker_nom, workstation, log_event=True)
        clear_worker_session_ui()
        st.rerun()

    sid = st.session_state.get("wk_session_id")
    if sid is None:
        # Au lieu de créer une nouvelle ligne, on réutilise / rattache la session ouverte existante
        sid = record_worker_session(
            worker_id,
            worker_nom,
            workstation,
            "CONNECTÉ",
            log_event=False,
            session_id=None,
        )
        if sid is not None:
            st.session_state["wk_session_id"] = sid
    else:
        exec_sql(
            """
            UPDATE worker_sessions
            SET statut = 'CONNECTÉ', workstation = ?, logout_at = NULL
            WHERE session_id = ?
            """,
            (workstation, int(sid)),
        )

    exec_sql(
        """
        UPDATE workers_accounts
        SET statut = 'CONNECTÉ',
            is_online = 1,
            force_logout = 0,
            last_seen = ?,
            workstation = ?
        WHERE UPPER(TRIM(worker_id)) = UPPER(TRIM(?))
        """,
        (now_local_str(), workstation, worker_id),
    )
