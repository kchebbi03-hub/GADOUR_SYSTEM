"""Page 5 — Liste de Tools : inventaire dark live, références unitaires par tool, détails et upsert."""
import pandas as pd
import streamlit as st

from gadour.db import exec_sql, load_df
from gadour.services.tools import init_tool_units_table
from gadour.ui.tables import render_dark_table


def render_tools_list(df_catalog: pd.DataFrame | None = None) -> None:
    """Tableau dark d'inventaire (relu en direct de la DB), références/détails par tool et upsert."""
    try:
        init_tool_units_table()
    except Exception as e:
        st.warning(f"Avertissement sync unités : {e}")

    # Toujours relire tools_catalog directement depuis SQLite pour refléter les commandes workers en temps réel
    df_live_catalog = load_df("SELECT * FROM tools_catalog ORDER BY tool_id ASC")
    if df_live_catalog.empty and df_catalog is not None and not df_catalog.empty:
        df_live_catalog = df_catalog.copy()

    col_l, col_r = st.columns([2.25, 1.35])

    with col_l:
        st.markdown(
            '<div class="cmd-card-header"><span>TOOLING INVENTORY</span><span class="cmd-card-badge">STOCK &amp; AVAILABILITY</span></div>',
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            if df_live_catalog.empty:
                st.info("Aucun tool dans la liste.")
            else:
                render_dark_table(
                    df_live_catalog[["tool_id", "nom", "reference", "quantite", "disponibilite", "temps_estime"]],
                    "tools",
                )

                st.markdown("---")
                labels = [
                    f"#{int(r['tool_id'])} • {r['nom']} ({r['reference']})"
                    for _, r in df_live_catalog.iterrows()
                ]
                tids = [int(r["tool_id"]) for _, r in df_live_catalog.iterrows()]

                picked_label = st.selectbox(
                    "Sélectionner une ligne / un tool pour ouvrir ses références et détails",
                    labels,
                    key="p5_pick_tool_detail",
                )
                picked_idx = labels.index(picked_label)
                picked_tid = tids[picked_idx]
                row_info = df_live_catalog.iloc[picked_idx]

                tab_refs, tab_details = st.tabs(
                    ["🔑 Références de chaque unité", "📋 Détails complets du tool"]
                )

                with tab_refs:
                    df_units = load_df(
                        """
                        SELECT
                            unit_code AS reference_unique,
                            status AS statut,
                            CASE
                                WHEN holder_name IS NOT NULL AND TRIM(holder_name) != ''
                                    THEN holder_name || COALESCE(' (' || holder_worker_id || ')', '') || ' • ' || COALESCE(holder_workstation, 'Poste non précisé')
                                ELSE 'Stock / Magasin Atelier'
                            END AS emplacement_exact,
                            COALESCE(updated_at, '—') AS mis_a_jour
                        FROM tool_units
                        WHERE tool_id = ?
                        ORDER BY unit_id ASC
                        """,
                        (picked_tid,),
                    )
                    if df_units.empty:
                        st.info("Aucune référence unitaire enregistrée pour ce tool.")
                    else:
                        render_dark_table(df_units, "units")

                with tab_details:
                    in_hand_cnt = load_df(
                        "SELECT COUNT(*) AS cnt FROM tool_units WHERE tool_id = ? AND status = 'WITH_WORKER'",
                        (picked_tid,),
                    )
                    nb_with_workers = int(in_hand_cnt.iloc[0]["cnt"]) if not in_hand_cnt.empty else 0
                    st.markdown(
                        f"""
- **TOOL_ID :** `{int(row_info['tool_id'])}`
- **NOM :** `{row_info['nom']}`
- **REFERENCE :** `{row_info['reference']}`
- **QUANTITE (Stock dispo) :** `{int(row_info['quantite'] or 0)}`
- **EN MAIN CHEZ WORKERS :** `{nb_with_workers}`
- **DISPONIBILITE :** `{row_info['disponibilite']}`
- **TEMPS_ESTIME :** `{row_info['temps_estime']}`
                        """
                    )

    with col_r:
        st.markdown(
            '<div class="cmd-card-header"><span>INVENTORY CONTROL</span><span class="cmd-card-badge">UPSERT TOOL</span></div>',
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            with st.form("p5_upsert_tool", clear_on_submit=True):
                t_nom = st.text_input("Nom du tool", placeholder="Ex: Perceuse")
                t_ref = st.text_input("Reference", placeholder="Ex: REF-PR-015")
                t_qte = st.number_input("Quantite", min_value=0, max_value=999, value=5, step=1)
                t_eta = st.text_input("Temps estime (si quantite = 0)", placeholder="Ex: 20 min")
                st.caption("Regle auto : 'Non disponible' si Quantite = 0, sinon 'Disponible'.")
                if st.form_submit_button("ENREGISTRER TOOL"):
                    if t_nom.strip() and t_ref.strip():
                        q_final = int(t_qte)
                        dispo_auto = "Non disponible" if q_final <= 0 else "Disponible"
                        eta_clean = (t_eta.strip() or "Non precise") if q_final <= 0 else None
                        exec_sql(
                            """
                            INSERT INTO tools_catalog (nom, reference, quantite, disponibilite, temps_estime)
                            VALUES (?, ?, ?, ?, ?)
                            ON CONFLICT(reference) DO UPDATE SET
                                nom = excluded.nom,
                                quantite = excluded.quantite,
                                disponibilite = excluded.disponibilite,
                                temps_estime = excluded.temps_estime
                            """,
                            (t_nom.strip(), t_ref.strip(), q_final, dispo_auto, eta_clean),
                        )
                        try:
                            init_tool_units_table()
                        except Exception as e:
                            st.warning(f"Avertissement sync unités : {e}")
                        st.rerun()
                    else:
                        st.warning("Remplis le Nom et la Reference du tool.")

    st.markdown(
        '<div class="cmd-footer"><div>SECTOR 05 // <span class="accent">INDUSTRIAL TOOLS CATALOG</span></div><div>NODE 05/06</div></div>',
        unsafe_allow_html=True,
    )