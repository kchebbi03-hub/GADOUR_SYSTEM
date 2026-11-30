# app.py : GADOUR — Industrial Intelligence Command Center ("Your Smart Industrial Employee")
"""Point d'entrée du dashboard admin : configuration de page, thème, navigation et routage."""
import os

import streamlit as st

from gadour.config import DB_PATH, MANUALS_DIR
from gadour.db import (
    init_db_and_tools,
    load_df,
    sync_accounts_and_sessions,
    sync_all_availability,
)
from gadour.ui.header import render_global_header
from gadour.ui.styles import ADMIN_CSS
from gadour.views.p1_overview import render_overview
from gadour.views.p2_tool_delivery import render_tool_delivery
from gadour.views.p3_diagnostics import render_diagnostics
from gadour.views.p4_assistant import render_assistant
from gadour.views.p5_tools_list import render_tools_list
from gadour.views.p6_workers import render_workers

st.set_page_config(
    page_title="GADOUR — Industrial Intelligence Command Center",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(ADMIN_CSS, unsafe_allow_html=True)

init_db_and_tools()
sync_all_availability()
sync_accounts_and_sessions()


@st.fragment(run_every=3)
def _render_live_admin_workspace(selected_page: str) -> None:
    """Recharge automatiquement les données et la vue active toutes les 3s sans refresh manuel."""
    sync_all_availability()
    df_tools = load_df("SELECT * FROM tool_requests ORDER BY id DESC")
    df_tickets = load_df("SELECT * FROM maintenance_tickets ORDER BY ticket_id DESC")
    df_voice = load_df("SELECT * FROM voice_interactions ORDER BY interaction_id DESC")
    df_catalog = load_df("SELECT * FROM tools_catalog ORDER BY tool_id ASC")
    df_sessions = load_df(
        "SELECT session_id, worker_id, worker_nom, workstation, statut, login_at, logout_at "
        "FROM worker_sessions ORDER BY session_id DESC LIMIT 200"
    )

    render_global_header(df_tools)

    if selected_page == "1. Aperçu & Cartographie":
        render_overview(df_tools, df_tickets)
    elif selected_page == "2. Tool Delivery":
        render_tool_delivery(df_tools, df_catalog)
    elif selected_page == "3. Diagnostic de Pannes":
        render_diagnostics(df_tickets)
    elif selected_page == "4. Assistant IA & Documents":
        render_assistant(df_voice)
    elif selected_page == "5. Liste de Tools":
        render_tools_list(df_catalog)
    elif selected_page == "6. Connexions & Workers":
        render_workers(df_sessions)


with st.sidebar:
    st.markdown("## ⚡ GADOUR")
    st.caption("Industrial Intelligence • v4.0")
    page = st.radio(
        "Navigation",
        [
            "1. Aperçu & Cartographie",
            "2. Tool Delivery",
            "3. Diagnostic de Pannes",
            "4. Assistant IA & Documents",
            "5. Liste de Tools",
            "6. Connexions & Workers",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"Database : {DB_PATH}")
    if os.path.exists(MANUALS_DIR):
        pdfs = [f for f in os.listdir(MANUALS_DIR) if f.lower().endswith(".pdf")]
        st.caption(f"Knowledge Base : {len(pdfs)} PDF")
    else:
        st.caption("Knowledge Base : dossier absent")

_render_live_admin_workspace(page)
