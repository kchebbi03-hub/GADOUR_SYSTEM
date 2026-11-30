"""Filtre d'historique par plage de dates (calendrier Streamlit)."""
from datetime import date, timedelta

import pandas as pd
import streamlit as st


def _reset_calendar_filter(state_key: str) -> None:
    """Callback du bouton 'TOUT L'HISTO' : désactive le filtre calendrier."""
    st.session_state[state_key] = False


def filter_by_date_range(
    df_in: pd.DataFrame,
    candidate_cols: list[str],
    date_range_val,
    filter_active: bool = False,
) -> pd.DataFrame:
    """Filtre un DataFrame sur une plage de dates [date_debut, date_fin] choisie via calendrier."""
    if df_in.empty or not filter_active:
        return df_in

    target_col = None
    for c in candidate_cols:
        if c in df_in.columns and df_in[c].notna().any():
            target_col = c
            break

    if target_col is None:
        return df_in

    if isinstance(date_range_val, (tuple, list)):
        if len(date_range_val) >= 2 and date_range_val[0] and date_range_val[1]:
            d_start, d_end = date_range_val[0], date_range_val[1]
            if d_start > d_end:
                d_start, d_end = d_end, d_start
        elif len(date_range_val) == 1 and date_range_val[0]:
            d_start = d_end = date_range_val[0]
        else:
            return df_in
    elif isinstance(date_range_val, date):
        d_start = d_end = date_range_val
    else:
        return df_in

    ts_start = pd.Timestamp(d_start).normalize()
    ts_end = pd.Timestamp(d_end).normalize()

    parsed_dt = pd.to_datetime(df_in[target_col], format="mixed", errors="coerce")
    row_days = parsed_dt.dt.normalize()

    mask = row_days.notna() & (row_days >= ts_start) & (row_days <= ts_end)
    return df_in[mask].copy()


def render_calendar_history_bar(df_in: pd.DataFrame, candidate_cols: list[str], prefix: str) -> pd.DataFrame:
    """Sélecteur calendrier simple sans texte explicatif long ni commentaire en bas."""
    today_d = date.today()
    active_key = f"{prefix}_cal_active"
    c_cal, c_mode, c_reset = st.columns([2.2, 1.4, 1.0])
    with c_cal:
        picked_range = st.date_input(
            "Période",
            value=(today_d - timedelta(days=1), today_d),
            key=f"{prefix}_cal_range",
            label_visibility="collapsed",
        )
    with c_mode:
        use_cal = st.checkbox(
            "Filtrer",
            value=False,
            key=active_key,
        )
    with c_reset:
        st.button(
            "TOUT L'HISTO",
            key=f"{prefix}_cal_reset",
            use_container_width=True,
            on_click=_reset_calendar_filter,
            args=(active_key,),
        )

    return filter_by_date_range(df_in, candidate_cols, picked_range, filter_active=use_cal)
