"""Page 4 — Assistant IA & Documents : moteur RAG, dépôt de manuels PDF et zone de chat."""
import os

import pandas as pd
import streamlit as st

from gadour.config import MANUALS_DIR
from gadour.db import exec_sql, load_df


def get_rag_engine():
    """Charge le moteur RAG (module `rag.py` optionnel) une seule fois par session."""
    if "gadour_rag" not in st.session_state:
        try:
            from rag import GadourRAG

            st.session_state["gadour_rag"] = GadourRAG()
        except Exception as e:
            st.session_state["gadour_rag"] = None
            st.session_state["rag_import_error"] = str(e)
    return st.session_state["gadour_rag"]


@st.fragment(run_every=3)
def _render_chat_stream(df_voice_fallback: pd.DataFrame) -> None:
    """Affiche et met à jour en direct les messages partagés entre le kiosk worker et l'admin."""
    df_live = load_df(
        "SELECT speaker, message, context_type, created_at FROM voice_interactions ORDER BY interaction_id DESC LIMIT 25"
    )
    chat_df = df_live if not df_live.empty else df_voice_fallback

    with st.container(border=True):
        if chat_df.empty:
            st.info("Aucun message.")
        else:
            ordered_df = chat_df.head(25).iloc[::-1]
            for _, row in ordered_df.iterrows():
                spk = str(row.get("speaker") or "Operator")
                msg = str(row.get("message") or "").replace("\n", "<br/>")
                cls = "cmd-bubble-right" if spk.strip().lower() == "gadour" else "cmd-bubble-left"
                st.markdown(
                    f'<div class="{cls}"><b>{spk}</b><br/>{msg}</div>',
                    unsafe_allow_html=True,
                )

        with st.form("p4_voice_add", clear_on_submit=True):
            msg_v = st.text_input("Message", placeholder="Saisir un message...")
            if st.form_submit_button("ENVOYER"):
                if msg_v.strip():
                    exec_sql(
                        "INSERT INTO voice_interactions (speaker, message, context_type) VALUES ('Admin', ?, 'Admin Chat')",
                        (msg_v.strip(),),
                    )
                    st.rerun()


def render_assistant(df_voice: pd.DataFrame) -> None:
    """Requête RAG, gestion des manuels PDF (import / aperçu / suppression) et zone de chat."""
    col_l, col_m, col_r = st.columns([1.25, 1.35, 1.3])

    with col_l:
        st.markdown('<div class="cmd-card-header"><span>NEURAL QUERY ENGINE</span><span class="cmd-card-badge">RAG COPILOT</span></div>', unsafe_allow_html=True)
        with st.container(border=True):
            rag = get_rag_engine()
            with st.form("p4_rag_form"):
                err_q = st.text_input("Code erreur", placeholder="Ex: E-402")
                txt_q = st.text_area("Question operateur", placeholder="Ex: Surchauffe moteur...")
                if st.form_submit_button("DIAGNOSTIQUER"):
                    if rag is None:
                        st.warning("Moteur rag.py non charge.")
                    elif not txt_q.strip() and not err_q.strip():
                        st.warning("Saisis une question ou un code erreur.")
                    else:
                        with st.spinner("Recherche RAG..."):
                            res = rag.diagnose(query=txt_q.strip(), error_code=err_q.strip())
                        st.markdown(
                            f'<div class="cmd-bubble-right"><b>GADOUR AI :</b><br/>{res["response"]}<br/><small style="color:#91B7A6;"><b>Source :</b> {res["source"]}</small></div>',
                            unsafe_allow_html=True,
                        )

    with col_m:
        st.markdown('<div class="cmd-card-header"><span>TECHNICAL MANUALS</span><span class="cmd-card-badge">PDF REPOSITORY</span></div>', unsafe_allow_html=True)
        with st.container(border=True):
            os.makedirs(MANUALS_DIR, exist_ok=True)

            uploaded_pdfs = st.file_uploader(
                "📥 Importer un manuel PDF",
                type=["pdf"],
                accept_multiple_files=True,
                key="upload_manuals_p4",
            )
            if uploaded_pdfs:
                for up in uploaded_pdfs:
                    save_path = os.path.join(MANUALS_DIR, up.name)
                    with open(save_path, "wb") as out_f:
                        out_f.write(up.getbuffer())
                st.success(f"{len(uploaded_pdfs)} fichier(s) importe(s) dans `{MANUALS_DIR}/`.")
                st.rerun()

            st.divider()
            files = sorted([f for f in os.listdir(MANUALS_DIR) if f.lower().endswith(".pdf")])

            if not files:
                st.info("Aucun manuel importe pour le moment.")
            else:
                for fn in files:
                    fp = os.path.join(MANUALS_DIR, fn)
                    c_name, c_rev, c_del = st.columns([2.2, 1.0, 0.8])
                    with c_name:
                        st.markdown(f"📄 **{fn}**")
                    with c_rev:
                        if st.button("👁️", key=f"rev_{fn}", use_container_width=True):
                            st.session_state["review_pdf_file"] = fn
                    with c_del:
                        if st.button("🗑️", key=f"del_{fn}", use_container_width=True):
                            try:
                                os.remove(fp)
                                if st.session_state.get("review_pdf_file") == fn:
                                    st.session_state.pop("review_pdf_file", None)
                                st.success(f"Supprime : {fn}")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erreur suppression : {e}")

                active_review = st.session_state.get("review_pdf_file")
                if active_review and active_review in files:
                    st.divider()
                    st.markdown(f"**📖 Review : `{active_review}`**")
                    rev_path = os.path.join(MANUALS_DIR, active_review)
                    extracted_text = ""
                    try:
                        from pypdf import PdfReader

                        reader = PdfReader(rev_path)
                        pages_preview = []
                        for idx, pg in enumerate(reader.pages[:3], start=1):
                            ptxt = (pg.extract_text() or "").strip()
                            pages_preview.append(f"--- Page {idx} ---\n{ptxt[:700]}")
                        extracted_text = "\n\n".join(pages_preview) if pages_preview else "Texte non extractible (PDF scanne/image)."
                    except Exception:
                        try:
                            import fitz

                            doc = fitz.open(rev_path)
                            pages_preview = []
                            for idx in range(min(3, len(doc))):
                                ptxt = (doc[idx].get_text() or "").strip()
                                pages_preview.append(f"--- Page {idx + 1} ---\n{ptxt[:700]}")
                            extracted_text = "\n\n".join(pages_preview) if pages_preview else "Texte non extractible."
                        except Exception:
                            extracted_text = "Installe `pypdf` pour lire l'apercu du texte du PDF directement ici."

                    st.text_area(
                        "Apercu contenu",
                        value=extracted_text,
                        height=180,
                        key=f"preview_area_{active_review}",
                    )
                    if st.button("Fermer la review", key="close_review_btn"):
                        st.session_state.pop("review_pdf_file", None)
                        st.rerun()

    with col_r:
        st.markdown('<div class="cmd-card-header"><span>CHAT ZONE </span><span class="cmd-card-badge">LIVE STREAM</span></div>', unsafe_allow_html=True)
        _render_chat_stream(df_voice)

    st.markdown(
        '<div class="cmd-footer"><div>SECTOR 04 // <span class="accent">AI ASSISTANT &amp; KNOWLEDGE BASE</span></div><div>NODE 04/06</div></div>',
        unsafe_allow_html=True,
    )