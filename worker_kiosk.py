"""worker_kiosk.py — Interface worker GADOUR : design mint/dark, persistance refresh, alertes temps réel."""
import streamlit as st

from gadour.config import WORKSTATIONS_LIST
from gadour.db import (
    exec_sql,
    get_conn,
    init_db_and_tools,
    load_df,
    now_local_str,
    sync_accounts_and_sessions,
    sync_all_availability,
)
from gadour.services.tools import (
    create_peer_tool_alerts,
    init_peer_requests_table,
    init_tool_units_table,
    insert_tool_request_and_decrement,
    respond_peer_tool_alert,
)

st.set_page_config(
    page_title="GADOUR — Worker Kiosk",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

KIOSK_CSS = """
<style>
    .stApp {
        background-color: #c7e3dc;
        color: #0f241c;
    }
    .block-container {
        max-width: 1500px;
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
    }
    .gadour-top-banner {
        background: #0b241b;
        border: 1px solid #163b2d;
        border-radius: 12px;
        padding: 14px 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
    }
    .gadour-banner-title {
        color: #f0fdf4;
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.3px;
    }
    .gadour-banner-sub {
        color: #99cbb8;
        font-size: 12.5px;
        margin-top: 2px;
    }
    .gadour-pill {
        background: #14532d;
        color: #86efac;
        border: 1px solid #22c55e;
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
    }
    .gadour-card {
        background: #bfe0d8;
        border: 1px solid #96c4b8;
        border-radius: 12px;
        padding: 18px 20px;
        margin-bottom: 16px;
    }
    .gadour-card-title {
        color: #0c2219;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 12px;
    }
    .peer-full-alert {
        background: #fffbeb;
        border: 1px solid #f59e0b;
        border-left: 6px solid #d97706;
        border-radius: 10px;
        padding: 14px 18px;
        margin-bottom: 10px;
        color: #1e293b;
    }
    div[data-testid="stForm"] {
        background: #bfe0d8;
        border: 1px solid #96c4b8;
        border-radius: 12px;
        padding: 18px 20px;
        margin-bottom: 16px;
    }
    .stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background-color: #22b573 !important;
        color: #062115 !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        height: 42px;
    }
    .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        background-color: #1ca366 !important;
        color: #051b11 !important;
    }
    label, .stRadio label, .stSelectbox label, .stNumberInput label, .stTextInput label, .stTextArea label {
        color: #0f241c !important;
        font-weight: 600 !important;
    }
</style>
"""
st.markdown(KIOSK_CSS, unsafe_allow_html=True)

init_db_and_tools()
sync_all_availability()
sync_accounts_and_sessions()
try:
    init_tool_units_table()
    init_peer_requests_table()
except Exception as e:
    st.warning(f"Avertissement initialisation tables outils : {e}")


def _load_worker_accounts() -> list[dict]:
    df_w = load_df(
        "SELECT worker_id, nom, passe, workstation FROM workers_accounts ORDER BY worker_id ASC"
    )
    rows: list[dict] = []
    if not df_w.empty:
        for _, r in df_w.iterrows():
            rows.append(
                {
                    "worker_id": str(r["worker_id"]).strip().upper(),
                    "nom": str(r["nom"]).strip(),
                    "passe": str(r["passe"]).strip(),
                    "workstation": str(r["workstation"]).strip(),
                }
            )
    return rows


def _get_active_session_for_worker(worker_id: str) -> dict | None:
    wid = str(worker_id).strip().upper()
    conn = get_conn()
    cur = conn.cursor()
    try:
        row = cur.execute(
            """
            SELECT session_id, worker_id, worker_nom, workstation
            FROM worker_sessions
            WHERE UPPER(TRIM(worker_id)) = ?
              AND logout_at IS NULL
              AND UPPER(TRIM(statut)) IN ('CONNECTÉ', 'CONNECTE')
            ORDER BY session_id DESC
            LIMIT 1
            """,
            (wid,),
        ).fetchone()
        if not row:
            return None
        return {
            "session_id": int(row["session_id"]),
            "worker_id": str(row["worker_id"]).strip().upper(),
            "worker_nom": str(row["worker_nom"]).strip(),
            "workstation": str(row["workstation"]).strip(),
        }
    finally:
        conn.close()


def _open_worker_session(worker_id: str, worker_nom: str, workstation: str) -> int | None:
    wid = str(worker_id).strip().upper()
    conn = get_conn()
    cur = conn.cursor()
    try:
        existing = cur.execute(
            """
            SELECT session_id FROM worker_sessions
            WHERE UPPER(TRIM(worker_id)) = ?
              AND logout_at IS NULL
              AND UPPER(TRIM(statut)) IN ('CONNECTÉ', 'CONNECTE')
            ORDER BY session_id DESC
            LIMIT 1
            """,
            (wid,),
        ).fetchone()
        if existing:
            sid = int(existing["session_id"])
            cur.execute(
                "UPDATE workers_accounts SET statut = 'CONNECTÉ', workstation = ? WHERE UPPER(TRIM(worker_id)) = ?",
                (workstation, wid),
            )
            conn.commit()
            return sid

        ts = now_local_str()
        cur.execute(
            """
            INSERT INTO worker_sessions (worker_id, worker_nom, workstation, statut, login_at, logout_at)
            VALUES (?, ?, ?, 'CONNECTÉ', ?, NULL)
            """,
            (wid, worker_nom, workstation, ts),
        )
        sid = int(cur.lastrowid)
        cur.execute(
            "UPDATE workers_accounts SET statut = 'CONNECTÉ', workstation = ? WHERE UPPER(TRIM(worker_id)) = ?",
            (workstation, wid),
        )
        conn.commit()
        return sid
    finally:
        conn.close()


def _close_worker_session(worker_id: str | None, session_id: int | None) -> None:
    ts = now_local_str()
    conn = get_conn()
    cur = conn.cursor()
    try:
        if session_id is not None:
            cur.execute(
                """
                UPDATE worker_sessions
                SET statut = 'DÉCONNECTÉ', logout_at = ?
                WHERE session_id = ? AND logout_at IS NULL
                """,
                (ts, int(session_id)),
            )
        if worker_id:
            wid = str(worker_id).strip().upper()
            cur.execute(
                """
                UPDATE worker_sessions
                SET statut = 'DÉCONNECTÉ', logout_at = ?
                WHERE UPPER(TRIM(worker_id)) = ? AND logout_at IS NULL
                """,
                (ts, wid),
            )
            cur.execute(
                "UPDATE workers_accounts SET statut = 'DÉCONNECTÉ' WHERE UPPER(TRIM(worker_id)) = ?",
                (wid,),
            )
        conn.commit()
    finally:
        conn.close()


def _restore_worker_session_from_params() -> dict | None:
    """Restaure la session worker après un refresh page via query_params + worker_sessions."""
    q_wid = str(st.query_params.get("w") or "").strip().upper()
    q_sid_raw = str(st.query_params.get("s") or "").strip()
    if not q_wid:
        return None

    conn = get_conn()
    cur = conn.cursor()
    try:
        if q_sid_raw.isdigit():
            row = cur.execute(
                """
                SELECT session_id, worker_id, worker_nom, workstation
                FROM worker_sessions
                WHERE session_id = ?
                  AND UPPER(TRIM(worker_id)) = ?
                  AND logout_at IS NULL
                LIMIT 1
                """,
                (int(q_sid_raw), q_wid),
            ).fetchone()
        else:
            row = cur.execute(
                """
                SELECT session_id, worker_id, worker_nom, workstation
                FROM worker_sessions
                WHERE UPPER(TRIM(worker_id)) = ?
                  AND logout_at IS NULL
                ORDER BY session_id DESC
                LIMIT 1
                """,
                (q_wid,),
            ).fetchone()

        if not row:
            return None

        return {
            "worker_id": str(row["worker_id"]).strip().upper(),
            "nom": str(row["worker_nom"]).strip(),
            "workstation": str(row["workstation"]).strip(),
            "session_id": int(row["session_id"]),
        }
    finally:
        conn.close()


@st.fragment(run_every=3)
def _render_top_peer_alerts(w_info: dict) -> None:
    """Vérifie automatiquement toutes les 3s les demandes d'outils envoyées par d'autres workers."""
    w_id_clean = str(w_info.get("worker_id") or "").strip().upper()
    w_nom_clean = str(w_info.get("nom") or "").strip().lower()

    df_alerts = load_df(
        """
        SELECT peer_id, tool_name, unit_code, requester_name, requester_workstation, created_at
        FROM tool_peer_requests
        WHERE status = 'PENDING_CONFIRM'
          AND (
              (? != '' AND UPPER(TRIM(COALESCE(holder_worker_id, ''))) = ?)
              OR LOWER(TRIM(COALESCE(holder_name, ''))) = ?
          )
        ORDER BY peer_id DESC
        """,
        (w_id_clean, w_id_clean, w_nom_clean),
    )

    if df_alerts.empty:
        return

    for _, al in df_alerts.iterrows():
        peer_id = int(al["peer_id"])
        st.markdown(
            f"""
            <div class="peer-full-alert">
                <div style="font-weight:800;font-size:15px;color:#92400e;">
                    🔔 Demande d'outil d'un collègue — {al['tool_name']} [{al['unit_code']}]
                </div>
                <div style="margin-top:4px;font-size:13.5px;">
                    <b>{al['requester_name']}</b> ({al['requester_workstation']}) a demandé cet outil (stock à 0).
                    Est-ce que tu as terminé ?
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c_still, c_conf = st.columns(2)
        with c_still:
            if st.button("Still use", key=f"peer_still_{peer_id}", use_container_width=True):
                respond_peer_tool_alert(peer_id, "STILL_USING")
                st.rerun()
        with c_conf:
            if st.button("Confirmer", key=f"peer_conf_{peer_id}", use_container_width=True):
                respond_peer_tool_alert(peer_id, "FINISHED")
                st.rerun()


@st.fragment(run_every=3)
def _render_peer_replies(worker_nom: str, worker_id: str) -> None:
    """Garde les réponses 'Confirmer' jusqu'au clic sur OK ; masque 'Still use' et 'En attente' après réponse."""
    if "dismissed_peer_confirm_ids" not in st.session_state:
        st.session_state["dismissed_peer_confirm_ids"] = set()

    df_peer_replies = load_df(
        """
        SELECT peer_id, tool_name, unit_code, holder_name, holder_workstation, status, responded_at
        FROM tool_peer_requests
        WHERE LOWER(TRIM(requester_name)) = LOWER(TRIM(?))
           OR (? != '' AND UPPER(TRIM(COALESCE(requester_worker_id, ''))) = ?)
        ORDER BY peer_id DESC
        LIMIT 15
        """,
        (worker_nom, worker_id, worker_id),
    )
    if df_peer_replies.empty:
        return

    visible_rows = []
    for _, pr in df_peer_replies.iterrows():
        peer_id = int(pr["peer_id"])
        st_c = str(pr["status"] or "PENDING_CONFIRM").upper()

        if st_c == "STILL_USING":
            continue
        if st_c == "FINISHED" and peer_id in st.session_state["dismissed_peer_confirm_ids"]:
            continue
        if st_c not in ("PENDING_CONFIRM", "FINISHED"):
            continue
        visible_rows.append(pr)

    if not visible_rows:
        return

    st.markdown('<div class="gadour-card">', unsafe_allow_html=True)
    st.markdown('<div class="gadour-card-title">Réponses des collègues</div>', unsafe_allow_html=True)
    for pr in visible_rows:
        peer_id = int(pr["peer_id"])
        st_c = str(pr["status"] or "PENDING_CONFIRM").upper()
        h_txt = f"{pr['holder_name']} ({pr['holder_workstation'] or 'Poste'})"
        ref_txt = f" [{pr['unit_code']}]" if pr["unit_code"] else ""

        if st_c == "FINISHED":
            st.success(f"✅ {h_txt} — **{pr['tool_name']}**{ref_txt} : **Confirmer**")
            if st.button("OK", key=f"ok_peer_conf_{peer_id}", use_container_width=True):
                st.session_state["dismissed_peer_confirm_ids"].add(peer_id)
                st.rerun()
        else:
            st.info(f"🕒 {h_txt} — **{pr['tool_name']}**{ref_txt} : **En attente...**")
    st.markdown("</div>", unsafe_allow_html=True)


# --- Restauration de session après refresh ---
if "worker_auth" not in st.session_state or not st.session_state["worker_auth"]:
    restored = _restore_worker_session_from_params()
    if restored:
        st.session_state["worker_auth"] = restored

# --- Écran de connexion Worker ---
if "worker_auth" not in st.session_state or not st.session_state["worker_auth"]:
    st.markdown(
        """
        <div class="gadour-top-banner">
            <div>
                <div class="gadour-banner-title">⚡ GADOUR — CONNEXION WORKER</div>
                <div class="gadour-banner-sub">Accès mobile atelier</div>
            </div>
            <div class="gadour-pill">AUTHENTIFICATION</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    accounts = _load_worker_accounts()
    account_labels = [f"{a['worker_id']} • {a['nom']}" for a in accounts]

    with st.form("worker_login_form"):
        st.markdown('<div class="gadour-card-title">Se connecter</div>', unsafe_allow_html=True)
        if account_labels:
            acc_idx = st.selectbox(
                "Compte Worker",
                options=list(range(len(account_labels))),
                format_func=lambda i: account_labels[i],
            )
        else:
            acc_idx = None
            st.text_input("Compte Worker", value="WK-101 • Yassine")

        pwd_input = st.text_input("Mot de passe", type="password", value="pass101")
        ws_choices = WORKSTATIONS_LIST if WORKSTATIONS_LIST else ["WS-01 • STOCK"]
        ws_selected = st.selectbox("Workstation", ws_choices)
        submit_login = st.form_submit_button("SE CONNECTER", use_container_width=True)

    if submit_login and accounts and acc_idx is not None:
        chosen_acc = accounts[acc_idx]
        if pwd_input.strip() == chosen_acc["passe"]:
            active_sess = _get_active_session_for_worker(chosen_acc["worker_id"])
            q_wid = str(st.query_params.get("w") or "").strip().upper()
            q_sid_raw = str(st.query_params.get("s") or "").strip()
            q_sid = int(q_sid_raw) if q_sid_raw.isdigit() else None

            same_browser_session = (
                active_sess is not None
                and q_wid == chosen_acc["worker_id"]
                and q_sid is not None
                and q_sid == active_sess["session_id"]
            )

            if active_sess is not None and not same_browser_session:
                st.error(
                    f"Le compte **{chosen_acc['worker_id']} • {chosen_acc['nom']}** est déjà connecté."
                )
            else:
                ws_final = ws_selected or chosen_acc["workstation"]
                sid = _open_worker_session(chosen_acc["worker_id"], chosen_acc["nom"], ws_final)
                st.session_state["worker_auth"] = {
                    "worker_id": chosen_acc["worker_id"],
                    "nom": chosen_acc["nom"],
                    "workstation": ws_final,
                    "session_id": sid,
                }
                if sid is not None:
                    st.query_params["w"] = chosen_acc["worker_id"]
                    st.query_params["s"] = str(sid)
                st.rerun()
        else:
            st.error("Mot de passe incorrect.")
    st.stop()


# --- Session active Worker ---
w_info = st.session_state["worker_auth"]
worker_id = str(w_info["worker_id"])
worker_nom = str(w_info["nom"])
workstation = str(w_info["workstation"])
session_id = w_info.get("session_id")

sid_ensured = _open_worker_session(worker_id, worker_nom, workstation)
if sid_ensured is not None:
    st.session_state["worker_auth"]["session_id"] = sid_ensured
    st.query_params["w"] = worker_id
    st.query_params["s"] = str(sid_ensured)

col_ban, col_quit = st.columns([5, 1])
with col_ban:
    st.markdown(
        f"""
        <div class="gadour-top-banner" style="margin-bottom:8px;">
            <div>
                <div class="gadour-banner-title">⚡ GADOUR — WORKER</div>
                <div class="gadour-banner-sub">{workstation}</div>
            </div>
            <div class="gadour-pill">{worker_nom} ({worker_id})</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_quit:
    if st.button("⎋ Quitter", key="btn_quit_worker", use_container_width=True):
        _close_worker_session(worker_id, session_id)
        st.session_state.pop("worker_auth", None)
        st.session_state.pop("pending_unavail_req", None)
        st.query_params.clear()
        st.rerun()

# Bannière d'alerte peer-to-peer en haut de la page complète (auto-refresh toutes les 3s)
_render_top_peer_alerts(w_info)

mode_page = st.radio(
    "Mode",
    ["1. Commandes Outils", "2. Signaler Panne"],
    horizontal=True,
    label_visibility="collapsed",
)

if mode_page == "1. Commandes Outils":
    df_cat = load_df(
        "SELECT tool_id, nom, reference, quantite, disponibilite, temps_estime "
        "FROM tools_catalog ORDER BY tool_id ASC"
    )

    if df_cat.empty:
        st.info("Aucun outil dans le catalogue.")
    else:
        tool_names = [str(r["nom"]) for _, r in df_cat.iterrows()]
        with st.form("worker_order_form", clear_on_submit=False):
            st.markdown('<div class="gadour-card-title">Demander un outil</div>', unsafe_allow_html=True)
            picked_idx = st.selectbox(
                "Outil",
                options=list(range(len(tool_names))),
                format_func=lambda i: tool_names[i],
            )
            cur_row = df_cat.iloc[picked_idx]
            cur_stock = int(cur_row["quantite"] or 0)

            qty_val = st.number_input("Quantité", min_value=1, max_value=20, value=1, step=1)
            prio_val = st.selectbox("Priorité", ["Normal", "Urgent", "Critique"])
            submit_order = st.form_submit_button("ENVOYER LA DEMANDE", use_container_width=True)

        if submit_order:
            chosen_name = str(cur_row["nom"])
            if cur_stock > 0:
                st.session_state.pop("pending_unavail_req", None)
                insert_tool_request_and_decrement(
                    op_name=worker_nom,
                    ws_name=workstation,
                    tool_name=chosen_name,
                    qty_val=int(qty_val),
                    prio_val=prio_val,
                    st_val="Delivered",
                    worker_id=worker_id,
                )
                st.success(f"Commande validée pour **{chosen_name}**.")
                st.rerun()
            else:
                st.session_state["pending_unavail_req"] = {
                    "tool_name": chosen_name,
                    "qty": int(qty_val),
                    "priority": prio_val,
                    "temps_estime": cur_row.get("temps_estime", "nan"),
                }
                st.rerun()

        pending_req = st.session_state.get("pending_unavail_req")
        if pending_req:
            est_time = str(pending_req.get("temps_estime") or "nan")
            st.markdown(
                f"""
                <div style="background:#d6d5d3;border:1px solid #e06c6c;border-left:5px solid #ef4444;border-radius:10px;padding:16px 18px;margin-top:8px;margin-bottom:12px;">
                    <div style="color:#f87171;font-weight:800;font-size:16px;margin-bottom:8px;">
                        ⚠️ Ce tool n'est pas disponible
                    </div>
                    <div style="color:#0b0f19;font-weight:700;font-size:15px;margin-bottom:4px;">
                        Tool : {pending_req['tool_name']}
                    </div>
                    <div style="color:#0b0f19;font-weight:700;font-size:15px;margin-bottom:12px;">
                        Temps estimé avant disponibilité : {est_time}
                    </div>
                    <div style="color:#065f46;font-weight:700;font-size:14.5px;">
                        Est-ce que tu veux quand même confirmer cette demande ?
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2)
            with c1:
                if st.button("CONFIRMER", key="btn_confirm_unavail", use_container_width=True):
                    insert_tool_request_and_decrement(
                        op_name=worker_nom,
                        ws_name=workstation,
                        tool_name=pending_req["tool_name"],
                        qty_val=pending_req["qty"],
                        prio_val=pending_req["priority"],
                        st_val="Pending",
                        worker_id=worker_id,
                    )
                    nb_sent = create_peer_tool_alerts(
                        tool_name=pending_req["tool_name"],
                        requester_name=worker_nom,
                        requester_workstation=workstation,
                        requester_worker_id=worker_id,
                    )
                    st.session_state.pop("pending_unavail_req", None)
                    if nb_sent > 0:
                        st.success(f"Message envoyé aux **{nb_sent}** collègue(s) détenant cet outil.")
                    else:
                        st.info("Demande enregistrée. Aucun autre collègue ne détient cet outil actuellement.")
                    st.rerun()
            with c2:
                if st.button("ANNULER", key="btn_cancel_unavail", use_container_width=True):
                    st.session_state.pop("pending_unavail_req", None)
                    st.rerun()

    # Mes commandes
    df_my_orders = load_df(
        """
        SELECT id, tool_requested, quantity, priority, status
        FROM tool_requests
        WHERE LOWER(TRIM(operator_name)) = LOWER(TRIM(?))
        ORDER BY id DESC
        LIMIT 20
        """,
        (worker_nom,),
    )
    st.markdown('<div class="gadour-card">', unsafe_allow_html=True)
    st.markdown('<div class="gadour-card-title">Mes commandes</div>', unsafe_allow_html=True)
    if not df_my_orders.empty:
        st.dataframe(df_my_orders, use_container_width=True, hide_index=True)
    else:
        st.caption("Aucune commande enregistrée.")
    st.markdown("</div>", unsafe_allow_html=True)

    # Mes outils / références en main
    df_my_units = load_df(
        """
        SELECT u.unit_code AS reference_unique,
               c.nom AS outil,
               COALESCE(u.holder_workstation, ?) AS poste,
               u.status AS statut
        FROM tool_units u
        JOIN tools_catalog c ON c.tool_id = u.tool_id
        WHERE u.status = 'WITH_WORKER'
          AND (
              (? != '' AND UPPER(TRIM(COALESCE(u.holder_worker_id, ''))) = ?)
              OR LOWER(TRIM(COALESCE(u.holder_name, ''))) = LOWER(TRIM(?))
          )
        ORDER BY u.unit_id DESC
        """,
        (workstation, worker_id, worker_id, worker_nom),
    )
    st.markdown('<div class="gadour-card">', unsafe_allow_html=True)
    st.markdown('<div class="gadour-card-title">Mes outils / références en main</div>', unsafe_allow_html=True)
    if not df_my_units.empty:
        st.dataframe(df_my_units, use_container_width=True, hide_index=True)
    else:
        st.caption("Aucun outil actuellement en main.")
    st.markdown("</div>", unsafe_allow_html=True)

    # Réponses des collègues
    _render_peer_replies(worker_nom, worker_id)

else:
    with st.form("worker_panne_form", clear_on_submit=True):
        st.markdown('<div class="gadour-card-title">Signaler une panne</div>', unsafe_allow_html=True)
        equip = st.text_input("Équipement")
        gravite = st.selectbox("Gravité", ["Faible", "Moyenne", "Élevée", "Critique"])
        desc = st.text_area("Description")
        sub_panne = st.form_submit_button("SOUMETTRE LE TICKET", use_container_width=True)

    if sub_panne:
        if equip.strip() and desc.strip():
            exec_sql(
                """
                INSERT INTO maintenance_tickets
                    (operator_name, workstation, equipment, severity, description, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'Open', ?)
                """,
                (worker_nom, workstation, equip.strip(), gravite, desc.strip(), now_local_str()),
            )
            st.success("Ticket enregistré.")
            st.rerun()
        else:
            st.warning("Merci de remplir l'équipement et la description.")