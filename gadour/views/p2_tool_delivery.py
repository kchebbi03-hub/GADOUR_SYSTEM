"""Page 2 — Tool Delivery : dispatch de commandes outils et historique trié par `assigned_at`."""
import pandas as pd
import streamlit as st

from gadour.db import exec_sql, now_local_str
from gadour.services.tools import insert_tool_request_and_decrement
from gadour.ui.filters import render_calendar_history_bar
from gadour.ui.tables import badge_p2, render_dark_table


def render_tool_delivery(df_tools: pd.DataFrame, df_catalog: pd.DataFrame) -> None:
    """Formulaire de commande (avec confirmation si outil indisponible) et file/historique des commandes."""
    col_l, col_r = st.columns([1.05, 2.55])

    tool_names_list = df_catalog["nom"].tolist() if not df_catalog.empty else ["Cle 12"]

    with col_l:
        st.markdown('<div class="cmd-card-header"><span>MISSION DISPATCH</span><span class="cmd-card-badge">OPERATOR</span></div>', unsafe_allow_html=True)
        with st.container(border=True):
            op = st.text_input("Operateur", placeholder="Operateur", key="p2_op")
            ws = st.text_input("Workstation", placeholder="Ex: Station A", key="p2_ws")
            tool = st.selectbox("Outil demande", tool_names_list, key="p2_tool")

            matched_row = df_catalog[df_catalog["nom"] == tool].iloc[0] if not df_catalog.empty and len(df_catalog[df_catalog["nom"] == tool]) > 0 else None
            avail_q = int(matched_row["quantite"]) if matched_row is not None and pd.notna(matched_row["quantite"]) else 0
            st.caption(f"Stock actuel ({tool}) : **{avail_q}** unite(s)")

            qty = st.number_input("Quantite", min_value=1, max_value=100, value=1, key="p2_qty")
            prio = st.selectbox("Priorite", ["Low", "Normal", "Urgent"], index=1, key="p2_prio")
            st.markdown(badge_p2(prio), unsafe_allow_html=True)
            st_init = st.selectbox("Statut initial", ["Pending", "Assigned"], index=1, key="p2_st")

            if st.button("ENVOYER LA DEMANDE", key="p2_submit_btn", use_container_width=True):
                if not op.strip() or not ws.strip() or not str(tool).strip():
                    st.warning("Remplis Operateur, Workstation et Outil demande.")
                else:
                    is_unavail = (avail_q <= 0) or (
                        matched_row is not None
                        and str(matched_row["disponibilite"]).strip().lower() != "disponible"
                    )
                    if is_unavail:
                        eta_val = (matched_row["temps_estime"] if matched_row is not None else None) or "Non precise"
                        st.session_state["pending_unavail_order"] = {
                            "operator_name": op.strip(),
                            "workstation": ws.strip(),
                            "tool_requested": str(tool).strip(),
                            "quantity": int(qty),
                            "priority": prio,
                            "status": st_init,
                            "temps_estime": eta_val,
                        }
                        st.rerun()
                    else:
                        insert_tool_request_and_decrement(op, ws, str(tool), int(qty), prio, st_init)
                        st.rerun()

            pending_order = st.session_state.get("pending_unavail_order")
            if pending_order:
                st.markdown(
                    f'<div class="unavail-box">'
                    f'<div style="font-weight:800;font-size:0.9rem;color:#FFA3A8;margin-bottom:4px;">⚠️ Ce tool n\'est pas disponible (Quantite = 0)</div>'
                    f'<div><b>Tool :</b> {pending_order["tool_requested"]}</div>'
                    f'<div><b>Temps estime avant disponibilite :</b> {pending_order["temps_estime"]}</div>'
                    f'<div style="margin-top:6px;color:#91B7A6;">Est-ce que tu veux quand meme confirmer cette commande ?</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )
                b_conf, b_canc = st.columns(2)
                with b_conf:
                    if st.button("CONFIRMER", key="btn_confirm_unavail", use_container_width=True):
                        insert_tool_request_and_decrement(
                            pending_order["operator_name"],
                            pending_order["workstation"],
                            pending_order["tool_requested"],
                            pending_order["quantity"],
                            pending_order["priority"],
                            pending_order["status"],
                        )
                        st.session_state.pop("pending_unavail_order", None)
                        st.rerun()
                with b_canc:
                    if st.button("ANNULER", key="btn_cancel_unavail", use_container_width=True):
                        st.session_state.pop("pending_unavail_order", None)
                        st.info("Commande annulee.")
                        st.rerun()

    with col_r:
        st.markdown('<div class="cmd-card-header"><span>ACTIVE DELIVERY QUEUE &amp; HISTORIQUE</span><span class="cmd-card-badge">LIVE ORDERS</span></div>', unsafe_allow_html=True)
        with st.container(border=True):
            df_tools_p2 = df_tools.copy()
            if not df_tools_p2.empty and "assigned_at" in df_tools_p2.columns:
                df_tools_p2["_sort_assigned"] = pd.to_datetime(df_tools_p2["assigned_at"], format="mixed", errors="coerce")
                df_tools_p2 = (
                    df_tools_p2.sort_values(by="_sort_assigned", ascending=False, na_position="last")
                    .drop(columns=["_sort_assigned"])
                )

            view_df = render_calendar_history_bar(df_tools_p2, ["assigned_at"], "p2_hist")
            flt = st.text_input("Rechercher", placeholder="Rechercher commande...")
            if not view_df.empty and flt.strip():
                view_df = view_df[view_df.apply(lambda r: flt.lower() in str(r.values).lower(), axis=1)]

            if view_df.empty:
                st.info("Aucune commande enregistrée sur cette période.")
            else:
                render_dark_table(view_df, "p2")
                c1, c2, c3 = st.columns([2.4, 2, 1.2])
                with c1:
                    sel_id = st.selectbox("ID Commande", df_tools["id"].tolist())
                with c2:
                    nxt_s = st.selectbox("Nouveau statut", ["Pending", "Assigned", "In delivery", "Delivered", "Failed"])
                with c3:
                    st.write("")
                    st.write("")
                    if st.button("METTRE A JOUR"):
                        ts_upd = now_local_str()
                        if nxt_s == "Assigned":
                            exec_sql("UPDATE tool_requests SET status = ?, assigned_at = ? WHERE id = ?", (nxt_s, ts_upd, int(sel_id)))
                        elif nxt_s in ["Delivered", "Failed"]:
                            exec_sql("UPDATE tool_requests SET status = ?, completed_at = ? WHERE id = ?", (nxt_s, ts_upd, int(sel_id)))
                        else:
                            exec_sql("UPDATE tool_requests SET status = ? WHERE id = ?", (nxt_s, int(sel_id)))
                        st.rerun()

    st.markdown(
        '<div class="cmd-footer"><div>SECTOR 02 // <span class="accent">TOOL DELIVERY LOGISTICS</span></div><div>NODE 02/06</div></div>',
        unsafe_allow_html=True,
    )
