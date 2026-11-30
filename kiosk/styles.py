"""Thème CSS du kiosk worker (mobile) : fond clair, cartes sombres, bouton flottant de chat."""

WORKER_CSS = """
    <style>
        html, body, .stApp, [data-testid="stAppViewContainer"] {
            background-color: #c3e0db !important;
            color: #102B27 !important;
        }
        .block-container {
            padding-bottom: 95px !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: rgba(16, 43, 39, 0.94) !important;
            border: 1px solid rgba(20, 46, 41, 0.6) !important;
            border-radius: 14px !important;
            padding: 8px 12px !important;
            color: #EFF8F3 !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] label,
        [data-testid="stVerticalBlockBorderWrapper"] p,
        [data-testid="stVerticalBlockBorderWrapper"] span {
            color: #EFF8F3 !important;
        }
        .stTextInput input, .stTextArea textarea, .stNumberInput input,
        [data-baseweb="select"] > div {
            background-color: #EFF8F3 !important;
            color: #102B27 !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            min-height: 44px !important;
        }
        div.stButton > button,
        div.stFormSubmitButton > button {
            background: linear-gradient(135deg, #36D69B 0%, #22B57F 100%) !important;
            color: #102B27 !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 800 !important;
            min-height: 46px !important;
        }
        div[class*="st-key-fab_chat_open"] {
            position: fixed !important;
            bottom: 22px !important;
            right: 20px !important;
            width: 58px !important;
            height: 58px !important;
            z-index: 99999 !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        div[class*="st-key-fab_chat_open"] button {
            width: 58px !important;
            height: 58px !important;
            min-height: 58px !important;
            border-radius: 50% !important;
            padding: 0 !important;
            font-size: 1.55rem !important;
            line-height: 1 !important;
            background: #102B27 !important;
            color: #36D69B !important;
            border: 2px solid #36D69B !important;
            box-shadow: 0 6px 18px rgba(16, 43, 39, 0.45) !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        .wk-banner {
            background: #102B27;
            color: #EFF8F3;
            border-radius: 14px;
            padding: 14px 16px;
            margin-bottom: 12px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }
        .wk-badge {
            background: rgba(54, 214, 155, 0.18);
            color: #5DE5AA;
            border: 1px solid #36D69B;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 700;
        }
        .unavail-box {
            background: rgba(228, 93, 101, 0.18);
            border: 1px solid #E45D65;
            border-left: 4px solid #E45D65;
            border-radius: 10px;
            padding: 12px 14px;
            margin-top: 10px;
            margin-bottom: 10px;
            color: #EFF8F3;
            font-size: 0.9rem;
        }
        .chat-bubble-user {
            background: rgba(54, 214, 155, 0.22);
            border: 1px solid rgba(54, 214, 155, 0.55);
            border-radius: 12px;
            padding: 10px 13px;
            margin-bottom: 8px;
            color: #EFF8F3;
        }
        .chat-bubble-bot {
            background: rgba(239, 248, 243, 0.10);
            border: 1px solid rgba(239, 248, 243, 0.22);
            border-radius: 12px;
            padding: 10px 13px;
            margin-bottom: 8px;
            color: #EFF8F3;
        }
    </style>
    """
