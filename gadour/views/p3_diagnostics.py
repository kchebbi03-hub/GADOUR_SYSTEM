"""Page 3 — Diagnostic de Pannes : tickets de maintenance, historique calendrier et copilote IA."""
import pandas as pd
import streamlit as st

from gadour.db import exec_sql
from gadour.ui.filters import render_calendar_history_bar
from gadour.ui.tables import badge_p3, render_dark_table


def render_diagnostics(df_tickets: pd.DataFrame) -> None:
    """Liste et création des tickets de panne, avec le panneau d'aide au diagnostic du ticket sélectionné."""
    col_l, col_r = st.columns([2.35, 1.15])

    with col_l:
        st.markdown('<div class="cmd-card-header"><span>MAINTENANCE TICKETS &amp; HISTORIQUE</span><span class="cmd-card-badge">TELEMETRY ALERTS</span></div>', unsafe_allow_html=True)
        with st.container(border=True):
            with st.expander("➕ Ajouter un Ticket de Panne"):
                with st.form("p3_add_ticket", clear_on_submit=True):
                    m_id = st.text_input("Machine", placeholder="Ex: Machine 1")
                    ws_t = st.text_input("Workstation", placeholder="Ex: Zone CNC")
                    err_c = st.text_input("Code Erreur", placeholder="Ex: E-402")
                    p_t = st.selectbox("Priorite", ["Low", "Medium", "High", "Critical"], index=2)
                    st.markdown(badge_p3(p_t), unsafe_allow_html=True)
                    symp = st.text_input("Symptomes", placeholder="Ex: Surchauffe")
                    desc = st.text_area("Description", placeholder="Details de la panne...")
                    if st.form_submit_button("ENREGISTRER TICKET"):
                        if m_id.strip() and desc.strip():
                            exec_sql(
                                "INSERT INTO maintenance_tickets (machine_id, workstation, error_code, symptoms, failure_description, priority, status) VALUES (?, ?, ?, ?, ?, ?, 'Pending')",
                                (m_id.strip(), ws_t.strip() or "Atelier", err_c.strip() or None, symp.strip() or None, desc.strip(), p_t),
                            )
                            st.rerun()

            tickets_view = render_calendar_history_bar(df_tickets, ["created_at", "updated_at"], "p3_hist")

            if tickets_view.empty:
                st.info("Aucun ticket de panne sur cette période.")
                cur_ticket = None
            else:
                render_dark_table(tickets_view, "p3")
                sel_tid = st.selectbox("Ticket ID", tickets_view["ticket_id"].tolist())
                cur_ticket = tickets_view[tickets_view["ticket_id"] == sel_tid].iloc[0]

    with col_r:
        st.markdown('<div class="cmd-card-header"><span>AI DIAGNOSTIC COPILOT</span><span class="cmd-card-badge">PREDICTIVE</span></div>', unsafe_allow_html=True)
        with st.container(border=True):
            if cur_ticket is None:
                st.info("Selectionne un ticket pour afficher l'assistance IA.")
            else:
                cause = cur_ticket["symptoms"] or cur_ticket["failure_description"]
                st.markdown(
                    f'<div style="font-size:0.78rem;color:#91B7A6;">Cause probable identifiee :</div>'
                    f'<div style="font-size:1.05rem;font-weight:700;color:#5DE5AA;margin:4px 0 6px 0;">{cause}</div>'
                    f'{badge_p3(str(cur_ticket["priority"]))}'
                    f'<div style="background:#102B27;border:1px solid rgba(93,229,170,0.25);padding:9px 11px;border-radius:8px;font-size:0.82rem;margin-bottom:10px;color:#EFF8F3;">'
                    f'<b>Machine :</b> {cur_ticket["machine_id"]} &nbsp;|&nbsp; <b>Code :</b> {cur_ticket["error_code"] or "—"}'
                    f"</div>",
                    unsafe_allow_html=True,
                )
                st.write("• Verifier temperature, capteurs et alimentation.")
                st.write("• Consulter le manuel technique dans la page Assistant IA.")
                nxt_st = st.selectbox("Statut ticket", ["Pending", "In Progress", "Resolved", "Failed"])
                if st.button("VALIDER"):
                    exec_sql("UPDATE maintenance_tickets SET status = ? WHERE ticket_id = ?", (nxt_st, int(cur_ticket["ticket_id"])))
                    st.rerun()

    st.markdown(
        '<div class="cmd-footer"><div>SECTOR 03 // <span class="accent">FAILURE DIAGNOSTICS &amp; HEALTH</span></div><div>NODE 03/06</div></div>',
        unsafe_allow_html=True,
    )
