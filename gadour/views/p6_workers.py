"""Page 6 — Connexions & Workers : historique live des connexions et administration des comptes."""
import pandas as pd
import streamlit as st

from gadour.config import WORKSTATIONS_LIST
from gadour.db import exec_sql, load_df, sync_accounts_and_sessions
from gadour.services.workers import normalize_session_status
from gadour.ui.filters import render_calendar_history_bar


@st.fragment(run_every=2)
def render_live_worker_connections_block(df_sessions_init: pd.DataFrame) -> None:
    """Connexions en direct (rafraîchies toutes les 2 s) et historique filtrable par date."""
    sync_accounts_and_sessions()

    df_online_now = load_df(
        """
        SELECT MAX(session_id) AS session_id, worker_id, worker_nom, workstation, statut, MAX(login_at) AS login_at
        FROM worker_sessions
        WHERE logout_at IS NULL AND UPPER(TRIM(statut)) IN ('CONNECTÉ', 'CONNECTE')
        GROUP BY UPPER(TRIM(worker_id))
        ORDER BY session_id DESC
        """
    )

    df_sess_now = load_df(
        "SELECT session_id, worker_id, worker_nom, workstation, statut, login_at, logout_at "
        "FROM worker_sessions ORDER BY session_id DESC LIMIT 200"
    )
    sess_df = df_sess_now if not df_sess_now.empty else df_sessions_init
    if not sess_df.empty and "statut" in sess_df.columns:
        sess_df = sess_df.copy()
        sess_df["statut"] = sess_df["statut"].apply(normalize_session_status)

    with st.container(border=True):
        if not df_online_now.empty:
            noms_actifs = "  |  ".join(
                f"{r['worker_nom']} ({r['worker_id']} • {r['workstation']} • {r['login_at']})"
                for _, r in df_online_now.iterrows()
            )
            st.success(f"🟢 En ligne maintenant ({len(df_online_now)}) : {noms_actifs}")
        else:
            st.caption("Aucun worker en ligne maintenant.")

        sess_view = render_calendar_history_bar(sess_df, ["login_at"], "p6_sess")

        if sess_view.empty:
            st.info("Aucune connexion enregistrée sur la période choisie.")
        else:
            ths_s = "".join(f"<th>{c}</th>" for c in sess_view.columns)
            trs_s = []
            for _, r_s in sess_view.iterrows():
                tds_s = []
                for c_s in sess_view.columns:
                    val_s = "—" if pd.isna(r_s[c_s]) or str(r_s[c_s]).strip() == "" else str(r_s[c_s])
                    if c_s == "statut":
                        if val_s == "CONNECTÉ":
                            inner_s = f'<span class="glow-green">● {val_s}</span>'
                        else:
                            inner_s = f'<span class="glow-red">● {val_s}</span>'
                    else:
                        inner_s = val_s
                    tds_s.append(f'<td style="background-color:#102B27;color:#EFF8F3;">{inner_s}</td>')
                trs_s.append(f"<tr>{''.join(tds_s)}</tr>")
            st.markdown(
                f'<div class="gadour-table-wrap"><table><thead><tr>{ths_s}</tr></thead><tbody>{"".join(trs_s)}</tbody></table></div>',
                unsafe_allow_html=True,
            )


@st.fragment(run_every=2)
def render_live_worker_accounts_block() -> None:
    """Liste des comptes workers (rafraîchie toutes les 2 s), ajout/modification et suppression."""
    sync_accounts_and_sessions()
    df_acc_now = load_df(
        "SELECT worker_id, nom, workstation, statut FROM workers_accounts ORDER BY worker_id ASC"
    )

    with st.container(border=True):
        with st.expander("➕ Ajouter / Modifier un Compte Worker"):
            with st.form("p6_upsert_worker", clear_on_submit=True):
                c_a1, c_a2 = st.columns(2)
                with c_a1:
                    new_wid = st.text_input("ID Worker", placeholder="Ex: WK-106")
                    new_wnom = st.text_input("Nom Worker", placeholder="Ex: Nadia")
                with c_a2:
                    new_wpasse = st.text_input("Mot de passe", type="password", placeholder="Ex: pass106")
                    new_wws = st.selectbox("Workstation par défaut", WORKSTATIONS_LIST, index=0)

                if st.form_submit_button("ENREGISTRER COMPTE", use_container_width=True):
                    if new_wid.strip() and new_wnom.strip() and new_wpasse.strip():
                        wid_clean = new_wid.strip().upper()
                        exec_sql(
                            """
                            INSERT INTO workers_accounts (worker_id, nom, passe, workstation, statut)
                            VALUES (?, ?, ?, ?, 'DÉCONNECTÉ')
                            ON CONFLICT(worker_id) DO UPDATE SET
                                nom = excluded.nom,
                                passe = excluded.passe,
                                workstation = excluded.workstation
                            """,
                            (wid_clean, new_wnom.strip(), new_wpasse.strip(), str(new_wws)),
                        )
                        st.success(f"Compte {wid_clean} ({new_wnom.strip()}) enregistré.")
                    else:
                        st.warning("Remplis ID Worker, Nom et Mot de passe.")

        if df_acc_now.empty:
            st.info("Aucun compte worker enregistré.")
        else:
            ths_a = "".join(f"<th>{c}</th>" for c in df_acc_now.columns)
            trs_a = []
            for _, r_a in df_acc_now.iterrows():
                tds_a = []
                for c in df_acc_now.columns:
                    val_a = str(r_a[c])
                    if c == "statut":
                        if normalize_session_status(val_a) == "CONNECTÉ":
                            inner_a = '<span class="glow-green">● CONNECTÉ</span>'
                        else:
                            inner_a = '<span class="glow-red">● DÉCONNECTÉ</span>'
                    else:
                        inner_a = val_a
                    tds_a.append(f'<td style="background-color:#102B27;color:#EFF8F3;">{inner_a}</td>')
                trs_a.append(f"<tr>{''.join(tds_a)}</tr>")
            st.markdown(
                f'<div class="gadour-table-wrap"><table><thead><tr>{ths_a}</tr></thead><tbody>{"".join(trs_a)}</tbody></table></div>',
                unsafe_allow_html=True,
            )

            c_del1, c_del2 = st.columns([2.6, 1.4])
            with c_del1:
                del_wid = st.selectbox("Supprimer un compte", df_acc_now["worker_id"].tolist(), key="p6_del_wid")
            with c_del2:
                st.write("")
                st.write("")
                if st.button("SUPPRIMER", key="p6_del_btn", use_container_width=True):
                    exec_sql("DELETE FROM workers_accounts WHERE worker_id = ?", (del_wid,))


def render_workers(df_sessions: pd.DataFrame) -> None:
    """Assemble la page 6 : connexions en direct puis gestion des comptes."""
    st.markdown(
        '<div class="cmd-card-header"><span>WORKERS CONNEXIONS &amp; HISTORIQUE</span><span class="cmd-card-badge">LIVE AUTH</span></div>',
        unsafe_allow_html=True,
    )
    render_live_worker_connections_block(df_sessions)

    st.markdown(
        '<div class="cmd-card-header"><span>GESTION COMPTES WORKERS</span><span class="cmd-card-badge">ACCOUNTS ADMIN</span></div>',
        unsafe_allow_html=True,
    )
    render_live_worker_accounts_block()

    st.markdown(
        '<div class="cmd-footer"><div>SECTOR 06 // <span class="accent">WORKERS SESSIONS &amp; ACCOUNTS</span></div><div>NODE 06/06</div></div>',
        unsafe_allow_html=True,
    )
