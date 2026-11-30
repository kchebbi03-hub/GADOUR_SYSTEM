"""Tableaux HTML sombres et badges de priorité/statut (thème industriel)."""
import pandas as pd
import streamlit as st


def badge_p2(val: str) -> str:
    """Pastille de priorité pour Tool Delivery (Low / Normal / Urgent)."""
    if val == "Urgent":
        bg, fg = "#E45D65", "#102B27"
    elif val == "Normal":
        bg, fg = "#E6B653", "#102B27"
    else:
        bg, fg = "#36D69B", "#102B27"
    return f'<span class="prio-pill" style="background-color:{bg};color:{fg};">{val.upper()}</span>'


def cell_style_p2(col: str, val: str) -> str:
    return "background-color:#102B27;color:#EFF8F3;"


def badge_p3(val: str) -> str:
    """Pastille de priorité pour le diagnostic (Low / Medium / High / Critical)."""
    if val == "Critical":
        bg, fg, border = "#102B27", "#EFF8F3", "border:1px solid #5DE5AA;"
    elif val == "High":
        bg, fg, border = "#E45D65", "#102B27", ""
    elif val == "Medium":
        bg, fg, border = "#E6B653", "#102B27", ""
    else:
        bg, fg, border = "#36D69B", "#102B27", ""
    return f'<span class="prio-pill" style="background-color:{bg};color:{fg};{border}">{val.upper()}</span>'


def cell_style_p3(col: str, val: str) -> str:
    return "background-color:#102B27;color:#EFF8F3;"


def cell_style_tools(col: str, val: str) -> str:
    """Couleur de cellule pour la liste des tools (quantité et disponibilité)."""
    v = "" if val is None else str(val)
    if col == "disponibilite":
        if v.strip().lower() == "disponible":
            return "background-color:#102B27;color:#4ADE80;font-weight:800;"
        return "background-color:#102B27;color:#F87171;font-weight:800;"
    if col == "quantite":
        try:
            q = int(float(v))
            if q <= 0:
                return "background-color:#102B27;color:#F87171;font-weight:800;font-family:'JetBrains Mono',monospace;"
            return "background-color:#102B27;color:#4ADE80;font-weight:800;font-family:'JetBrains Mono',monospace;"
        except Exception:
            pass
    return "background-color:#102B27;color:#EFF8F3;"


def format_cell_html(col: str, txt_v: str, mode: str) -> str:
    """Contenu HTML d'une cellule selon le mode de tableau ('p2', 'p3' ou 'tools')."""
    low = txt_v.strip().lower()
    if mode in ("p2", "p3") and col == "priority":
        if low == "critical":
            return f'<span class="glow-critical">🔥 {txt_v}</span>'
        if low in ("urgent", "high"):
            return f'<span class="glow-red">● {txt_v}</span>'
        if low in ("normal", "medium"):
            return f'<span class="glow-amber">● {txt_v}</span>'
        return f'<span class="glow-green">● {txt_v}</span>'

    if mode in ("p2", "p3") and col == "status":
        if low in ("delivered", "completed", "resolved"):
            return f'<span class="glow-green">● {txt_v}</span>'
        if low == "failed":
            return f'<span class="glow-red">● {txt_v}</span>'
        return f'<span class="glow-amber">● {txt_v}</span>'

    if mode == "tools" and col == "disponibilite":
        if low == "disponible":
            return f'<span class="glow-green">● {txt_v}</span>'
        return f'<span class="glow-red">● {txt_v}</span>'

    return txt_v


def render_dark_table(df_in: pd.DataFrame, mode: str) -> None:
    """Affiche un DataFrame en tableau HTML sombre avec badges selon le mode."""
    if df_in.empty:
        return
    ths = "".join(f"<th>{col}</th>" for col in df_in.columns)
    rows_html = []
    for _, r in df_in.iterrows():
        tds = []
        for col in df_in.columns:
            raw_v = r[col]
            txt_v = "None" if pd.isna(raw_v) else str(raw_v)
            if mode == "p2":
                st_attr = cell_style_p2(col, txt_v)
            elif mode == "p3":
                st_attr = cell_style_p3(col, txt_v)
            else:
                st_attr = cell_style_tools(col, txt_v)
            cell_inner = format_cell_html(col, txt_v, mode)
            tds.append(f'<td style="{st_attr}">{cell_inner}</td>')
        rows_html.append(f"<tr>{''.join(tds)}</tr>")
    html_tbl = (
        f'<div class="gadour-table-wrap">'
        f"<table><thead><tr>{ths}</tr></thead><tbody>{''.join(rows_html)}</tbody></table>"
        f"</div>"
    )
    st.markdown(html_tbl, unsafe_allow_html=True)
