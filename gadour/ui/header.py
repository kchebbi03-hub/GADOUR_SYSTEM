"""Bandeau de commande global affiché en haut de chaque page admin."""
from datetime import datetime

import pandas as pd
import streamlit as st


def render_global_header(df_tools_data: pd.DataFrame) -> None:
    """Affiche le bandeau GADOUR avec l'état de la base et de la flotte robots."""
    has_active = (
        not df_tools_data.empty
        and "status" in df_tools_data.columns
        and len(df_tools_data[df_tools_data["status"].isin(["Pending", "Assigned", "In delivery"])]) > 0
    )
    robot_state = "ACTIVE FLEET" if has_active else "STANDBY READY"
    robot_dot = "dot-live" if has_active else "dot-amber"
    now_str = datetime.now().strftime("%d/%m/%Y • %H:%M")

    st.markdown(
        f"""
        <div class="cmd-header">
            <div class="cmd-brand-wrap">
                <div class="cmd-logo-mark">G4</div>
                <div>
                    <div class="cmd-title">GADOUR — INDUSTRIAL INTELLIGENCE COMMAND CENTER</div>
                    <div class="cmd-tagline">Your Smart Industrial Employee</div>
                </div>
            </div>
            <div class="cmd-meta-group">
                <div class="status-chip"><span class="dot-live"></span>SQLITE CORE: ONLINE</div>
                <div class="status-chip"><span class="{robot_dot}"></span>FLEET GADOUR: {robot_state}</div>
                <div class="status-chip">{now_str}</div>
                <div class="status-chip">OP // FLOOR-CMD</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
