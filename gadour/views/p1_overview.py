"""Page 1 — Aperçu & Cartographie : KPI télémétrie et carte digitale de l'atelier."""
import pandas as pd
import streamlit as st

from gadour.ui.twin_map import build_twin_map_html


def render_overview(df_tools: pd.DataFrame, df_tickets: pd.DataFrame) -> None:
    """Affiche les KPI (missions actives, taux de livraison, tickets) et la carte digitale."""
    col_l, col_r = st.columns([1.0, 3.0])

    total_t = len(df_tools)
    done_t = len(df_tools[df_tools["status"] == "Delivered"]) if not df_tools.empty and "status" in df_tools.columns else 0
    rate_num = int((done_t / total_t) * 100) if total_t > 0 else 92
    rate_txt = f"{rate_num}%"
    active_t = len(df_tools[df_tools["status"].isin(["Pending", "Assigned", "In delivery"])]) if not df_tools.empty and "status" in df_tools.columns else 0
    open_tickets = len(df_tickets[df_tickets["status"] != "Resolved"]) if not df_tickets.empty and "status" in df_tickets.columns else len(df_tickets)

    with col_l:
        kpi_box = (
            '<div class="cmd-card">'
            '<div class="cmd-card-header" style="color:#EFF8F3;border-bottom-color:rgba(93,229,170,0.22);"><span>TELEMETRY & KPI</span><span class="cmd-card-badge">REAL-TIME</span></div>'
            f'<div class="cmd-ring"><div class="cmd-ring-val">{active_t}</div><div class="cmd-ring-lbl">ACTIVE TASKS</div></div>'
            f'<div style="text-align:center;font-size:0.78rem;color:#91B7A6;margin-bottom:12px;">Total missions : <b style="color:#EFF8F3;">{total_t}</b></div>'
            f'<div class="cmd-ring"><div class="cmd-ring-val">{rate_txt}</div><div class="cmd-ring-lbl">DELIVERY RATE</div></div>'
            f'<div class="cmd-bar-track"><div class="cmd-bar-fill" style="width:{min(max(rate_num, 5), 100)}%;"></div></div>'
            f'<div style="display:flex;justify-content:space-between;font-size:0.78rem;color:#91B7A6;">'
            f'<span>Maintenance Tickets</span><span style="color:#E6B653;font-family:\'JetBrains Mono\',monospace;font-weight:700;">{open_tickets} / {len(df_tickets)}</span>'
            f'</div>'
            "</div>"
        )
        st.markdown(kpi_box, unsafe_allow_html=True)

    with col_r:
        moving = df_tools[df_tools["status"].isin(["Assigned", "In delivery"])] if not df_tools.empty and "status" in df_tools.columns else pd.DataFrame()
        if not moving.empty:
            m_row = moving.iloc[0]
            info_m = f"CORRIDOR DELIVERY • MISSION #{m_row['id']} → DROP-OFF {m_row['workstation']} ({m_row['tool_requested']} • {m_row['status']})"
        else:
            info_m = "CLEAR CORRIDOR • LIVRAISON AUX POINTS DEVANT CHAQUE WORKSTATION (SANS ENTRER DEDANS)"
        st.markdown(build_twin_map_html(info_m), unsafe_allow_html=True)

    st.markdown(
        '<div class="cmd-footer"><div>SECTOR 01 // <span class="accent">OVERVIEW &amp; DIGITAL TWIN</span></div><div>NODE 01/06</div></div>',
        unsafe_allow_html=True,
    )
