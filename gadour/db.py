"""Accès SQLite partagé (admin + kiosk) : connexion WAL, helpers SQL, synchronisation et initialisation."""
import sqlite3
from datetime import datetime

import pandas as pd
import streamlit as st

from gadour.config import DB_PATH, SCHEMA_PATH, WORKERS_ACCOUNTS_SEED


def now_local_str() -> str:
    """Horodatage local au format SQL `YYYY-MM-DD HH:MM:SS`."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_conn() -> sqlite3.Connection:
    """Ouvre une connexion SQLite en mode WAL avec délai d'attente occupé."""
    conn = sqlite3.connect(DB_PATH, timeout=15.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=15000;")
    return conn


def load_df(query: str, params: tuple = ()) -> pd.DataFrame:
    """Exécute une requête SELECT et retourne un DataFrame (vide en cas d'erreur)."""
    conn = get_conn()
    try:
        df = pd.read_sql_query(query, conn, params=params)
    except Exception:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df


def exec_sql(query: str, params: tuple = ()) -> None:
    """Exécute une requête d'écriture et valide la transaction."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params)
    conn.commit()
    conn.close()


def sync_accounts_and_sessions() -> None:
    """Synchronise le statut des comptes depuis les sessions ouvertes dans worker_sessions."""
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("PRAGMA table_info(worker_sessions)")
        if not cur.fetchall():
            return

        cur.execute("PRAGMA table_info(workers_accounts)")
        w_cols = [r[1] for r in cur.fetchall()]
        if "statut" in w_cols:
            cur.execute("SELECT DISTINCT UPPER(TRIM(worker_id)) FROM workers_accounts")
            w_ids = [r[0] for r in cur.fetchall() if r[0]]
            for wid in w_ids:
                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM worker_sessions
                    WHERE UPPER(TRIM(worker_id)) = ?
                      AND logout_at IS NULL
                      AND UPPER(TRIM(statut)) IN ('CONNECTÉ', 'CONNECTE')
                    """,
                    (wid,),
                )
                open_cnt = int(cur.fetchone()[0] or 0)
                new_acc_st = "CONNECTÉ" if open_cnt > 0 else "DÉCONNECTÉ"
                cur.execute(
                    "UPDATE workers_accounts SET statut = ? WHERE UPPER(TRIM(worker_id)) = ?",
                    (new_acc_st, wid),
                )
        conn.commit()
    finally:
        conn.close()


def sync_all_availability() -> None:
    """Disponibilite = 'Non disponible' UNIQUEMENT si quantite <= 0, sinon 'Disponible'."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE tools_catalog
        SET disponibilite = CASE
            WHEN COALESCE(quantite, 0) <= 0 THEN 'Non disponible'
            ELSE 'Disponible'
        END
        """
    )
    conn.commit()
    conn.close()


def init_db_and_tools() -> None:
    """Crée le schéma (schema.sql + tables complémentaires), seed les comptes et le catalogue.

    Exécuté une seule fois par session Streamlit (flag `db_checked`).
    """
    if not st.session_state.get("db_checked"):
        try:
            with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
                sql_script = f.read()
            conn = get_conn()
            conn.executescript(sql_script)
            conn.commit()
            conn.close()
        except FileNotFoundError:
            pass

        conn = get_conn()
        cur = conn.cursor()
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
        cur.execute("PRAGMA table_info(tools_catalog)")
        cols = [r[1] for r in cur.fetchall()]
        if "quantite" not in cols:
            cur.execute("ALTER TABLE tools_catalog ADD COLUMN quantite INTEGER NOT NULL DEFAULT 1")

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

        cur.executemany(
            """
            INSERT OR IGNORE INTO workers_accounts (worker_id, nom, passe, workstation, statut)
            VALUES (?, ?, ?, ?, ?)
            """,
            WORKERS_ACCOUNTS_SEED,
        )

        cur.execute("SELECT COUNT(*) FROM tools_catalog")
        if cur.fetchone()[0] == 0:
            default_tools = [
                ("Cle 12", "REF-CL-012", 5, "Disponible", None),
                ("Tournevis Cruciforme", "REF-TR-004", 0, "Non disponible", "15 min"),
                ("Pied a Coulisse", "REF-PC-009", 3, "Disponible", None),
                ("Cle Dynamometrique", "REF-CD-021", 0, "Non disponible", "25 min"),
                ("Pince Coupante", "REF-PN-007", 4, "Disponible", None),
            ]
            cur.executemany(
                "INSERT INTO tools_catalog (nom, reference, quantite, disponibilite, temps_estime) VALUES (?, ?, ?, ?, ?)",
                default_tools,
            )
        conn.commit()
        conn.close()
        sync_all_availability()
        sync_accounts_and_sessions()
        st.session_state["db_checked"] = True
