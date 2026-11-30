"""Thème CSS du dashboard admin (palette émeraude / forêt, cartes, badges, tableaux)."""

ADMIN_CSS = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap');

        :root {
            --bg-void: #c3e0db;
            --bg-forest: #102B27;
            --bg-panel: #142E29;
            --bg-glass: rgba(16, 43, 39, 0.92);
            --accent-emerald: #36D69B;
            --accent-mint: #5DE5AA;
            --text-primary: #EFF8F3;
            --text-secondary: #91B7A6;
            --warn-amber: #E6B653;
            --err-red: #E45D65;
            --border-subtle: rgba(16, 43, 39, 0.25);
            --border-strong: rgba(20, 46, 41, 0.55);
        }

        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: var(--bg-void) !important;
            color: var(--bg-forest) !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        .main .block-container {
            padding-top: 1.15rem !important;
            padding-bottom: 2rem !important;
            max-width: 100% !important;
        }

        /* Sidebar Command Rail */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #102B27 0%, #142E29 100%) !important;
            border-right: 1px solid var(--border-strong) !important;
        }
        [data-testid="stSidebar"] * {
            color: var(--text-primary) !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] {
            gap: 6px !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            background-color: rgba(20, 46, 41, 0.75) !important;
            border: 1px solid rgba(93, 229, 170, 0.22) !important;
            border-radius: 10px !important;
            padding: 10px 14px !important;
            margin-bottom: 4px !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            transition: all 0.2s ease !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background-color: rgba(20, 46, 41, 0.98) !important;
            border-color: var(--accent-mint) !important;
            transform: translateX(3px);
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            background: linear-gradient(90deg, rgba(54, 214, 155, 0.25) 0%, rgba(20, 46, 41, 0.98) 100%) !important;
            border-color: var(--accent-mint) !important;
            border-left: 4px solid var(--accent-mint) !important;
            color: var(--accent-mint) !important;
            font-weight: 700 !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {
            color: var(--accent-mint) !important;
        }

        /* Global Command Header */
        .cmd-header {
            background: linear-gradient(135deg, #102B27 0%, #142E29 100%);
            border: 1px solid var(--border-strong);
            border-radius: 14px;
            padding: 14px 20px;
            margin-bottom: 16px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 14px;
            color: var(--text-primary);
        }
        .cmd-brand-wrap {
            display: flex;
            align-items: center;
            gap: 14px;
        }
        .cmd-logo-mark {
            width: 42px;
            height: 42px;
            border-radius: 10px;
            background: rgba(54, 214, 155, 0.16);
            border: 1px solid var(--accent-emerald);
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--accent-mint);
            font-family: 'JetBrains Mono', monospace;
            font-weight: 700;
            font-size: 1.05rem;
        }
        .cmd-title {
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            color: var(--text-primary);
            margin: 0;
            line-height: 1.2;
        }
        .cmd-tagline {
            font-size: 0.76rem;
            color: var(--accent-mint);
            font-weight: 500;
            letter-spacing: 0.03em;
            margin-top: 2px;
        }
        .cmd-meta-group {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 10px;
        }
        .status-chip {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 5px 11px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
            background-color: rgba(16, 43, 39, 0.95);
            border: 1px solid rgba(93, 229, 170, 0.25);
            color: var(--text-primary);
            font-family: 'JetBrains Mono', monospace;
        }
        .dot-live {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: var(--accent-mint);
            animation: pulseDot 2s infinite;
        }
        .dot-amber {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: var(--warn-amber);
        }
        @keyframes pulseDot {
            0% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.45; transform: scale(1.15); }
            100% { opacity: 1; transform: scale(1); }
        }

        /* Command Footer */
        .cmd-footer {
            background: #102B27;
            border: 1px solid var(--border-strong);
            border-radius: 12px;
            padding: 10px 18px;
            margin-top: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--text-secondary);
            font-family: 'JetBrains Mono', monospace;
        }
        .cmd-footer span.accent {
            color: var(--accent-mint);
        }

        /* Industrial Cards */
        .cmd-card {
            background: var(--bg-glass);
            border: 1px solid var(--border-strong);
            border-radius: 14px;
            padding: 16px 18px;
            margin-bottom: 14px;
            color: var(--text-primary);
            transition: border-color 0.2s ease, transform 0.2s ease;
        }
        .cmd-card:hover {
            border-color: var(--accent-mint);
        }
        .cmd-card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--bg-forest);
            margin-bottom: 12px;
            padding-bottom: 8px;
            border-bottom: 1px solid rgba(16, 43, 39, 0.2);
        }
        .cmd-card-badge {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.7rem;
            color: var(--accent-mint);
            background: #102B27;
            border: 1px solid rgba(93, 229, 170, 0.35);
            padding: 2px 8px;
            border-radius: 999px;
        }

        /* Telemetry Ring */
        .cmd-ring {
            width: 118px;
            height: 118px;
            border-radius: 50%;
            border: 6px solid var(--accent-emerald);
            background: radial-gradient(circle at center, rgba(54, 214, 155, 0.16) 0%, #102B27 78%);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            margin: 10px auto 6px auto;
            transition: transform 0.25s ease, border-color 0.25s ease;
        }
        .cmd-ring:hover {
            transform: scale(1.03);
            border-color: var(--accent-mint);
        }
        .cmd-ring-val {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.45rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.1;
        }
        .cmd-ring-lbl {
            font-size: 0.62rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            color: var(--accent-mint);
            margin-top: 3px;
        }

        /* Progress Bar */
        .cmd-bar-track {
            width: 100%;
            height: 7px;
            border-radius: 999px;
            background: #c3e0db;
            border: 1px solid rgba(16, 43, 39, 0.3);
            overflow: hidden;
            margin: 6px 0 12px 0;
        }
        .cmd-bar-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--accent-emerald), var(--accent-mint));
            border-radius: 999px;
            transition: width 0.35s ease;
        }

        /* Priority Pills (Form badge) */
        .prio-pill {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
            letter-spacing: 0.04em;
            margin-top: 4px;
            margin-bottom: 8px;
        }

        /* Glowing Table Badges */
        .glow-green {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: 999px;
            background-color: #16A34A;
            color: #FFFFFF;
            font-weight: 800;
            font-size: 0.74rem;
            letter-spacing: 0.03em;
            box-shadow: 0 0 12px rgba(34, 197, 94, 0.95), 0 0 22px rgba(34, 197, 94, 0.55);
            animation: glowGreen 1.8s infinite alternate;
        }
        .glow-amber {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: 999px;
            background-color: #D97706;
            color: #FFFFFF;
            font-weight: 800;
            font-size: 0.74rem;
            letter-spacing: 0.03em;
            box-shadow: 0 0 12px rgba(245, 158, 11, 0.95), 0 0 22px rgba(245, 158, 11, 0.55);
            animation: glowAmber 1.8s infinite alternate;
        }
        .glow-red {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: 999px;
            background-color: #DC2626;
            color: #FFFFFF;
            font-weight: 800;
            font-size: 0.74rem;
            letter-spacing: 0.03em;
            box-shadow: 0 0 12px rgba(239, 68, 68, 0.95), 0 0 22px rgba(239, 68, 68, 0.55);
            animation: glowRed 1.8s infinite alternate;
        }
        .glow-critical {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 13px;
            border-radius: 999px;
            background-color: #991B1B;
            color: #FFFFFF;
            border: 1px solid #FCA5A5;
            font-weight: 900;
            font-size: 0.74rem;
            letter-spacing: 0.04em;
            box-shadow: 0 0 15px rgba(248, 113, 113, 1), 0 0 28px rgba(220, 38, 38, 0.85);
            animation: glowCritical 1.3s infinite alternate;
        }
        @keyframes glowGreen {
            from { box-shadow: 0 0 8px rgba(34, 197, 94, 0.75), 0 0 16px rgba(34, 197, 94, 0.4); }
            to   { box-shadow: 0 0 15px rgba(74, 222, 128, 1), 0 0 28px rgba(34, 197, 94, 0.75); }
        }
        @keyframes glowAmber {
            from { box-shadow: 0 0 8px rgba(245, 158, 11, 0.75), 0 0 16px rgba(245, 158, 11, 0.4); }
            to   { box-shadow: 0 0 15px rgba(251, 191, 36, 1), 0 0 28px rgba(245, 158, 11, 0.75); }
        }
        @keyframes glowRed {
            from { box-shadow: 0 0 8px rgba(239, 68, 68, 0.75), 0 0 16px rgba(239, 68, 68, 0.4); }
            to   { box-shadow: 0 0 15px rgba(248, 113, 113, 1), 0 0 28px rgba(239, 68, 68, 0.75); }
        }
        @keyframes glowCritical {
            from { box-shadow: 0 0 10px rgba(248, 113, 113, 0.85), 0 0 20px rgba(220, 38, 38, 0.6); }
            to   { box-shadow: 0 0 18px rgba(254, 202, 202, 1), 0 0 34px rgba(239, 68, 68, 0.95); }
        }

        /* Unavailable Tool Alert Card */
        .unavail-box {
            background: rgba(228, 93, 101, 0.16);
            border: 1px solid var(--err-red);
            border-left: 4px solid var(--err-red);
            border-radius: 10px;
            padding: 12px 14px;
            margin-top: 8px;
            margin-bottom: 10px;
            color: var(--text-primary);
            font-size: 0.85rem;
        }

        /* Chat Bubbles */
        .cmd-bubble-left {
            background: #102B27;
            border: 1px solid rgba(93, 229, 170, 0.25);
            border-radius: 12px;
            padding: 10px 12px;
            margin-bottom: 8px;
            font-size: 0.85rem;
            color: var(--text-primary);
        }
        .cmd-bubble-right {
            background: #142E29;
            border: 1px solid var(--accent-emerald);
            border-radius: 12px;
            padding: 10px 12px;
            margin-bottom: 8px;
            font-size: 0.85rem;
            color: var(--text-primary);
        }

        /* Inputs, Expander, Containers & File Uploader */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--bg-glass) !important;
            border: 1px solid var(--border-strong) !important;
            border-radius: 14px !important;
            color: var(--text-primary) !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] label,
        [data-testid="stVerticalBlockBorderWrapper"] p,
        [data-testid="stVerticalBlockBorderWrapper"] span {
            color: var(--text-primary) !important;
        }
        [data-testid="stExpander"],
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] summary {
            background-color: #102B27 !important;
            color: var(--text-primary) !important;
            border-color: rgba(93, 229, 170, 0.28) !important;
            border-radius: 10px !important;
        }
        .stTextInput input, .stTextArea textarea, .stNumberInput input, .stDateInput input,
        [data-baseweb="select"] > div {
            background-color: #c3e0db !important;
            color: #102B27 !important;
            border-color: rgba(16, 43, 39, 0.45) !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }
        .stTextInput input::placeholder, .stTextArea textarea::placeholder {
            color: rgba(16, 43, 39, 0.65) !important;
        }
        .stTextInput input:focus, .stTextArea textarea:focus {
            border-color: #102B27 !important;
        }

        /* File Uploader Dark Industrial Theme */
        [data-testid="stFileUploader"],
        [data-testid="stFileUploader"] > div,
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploaderDropzone"] {
            background-color: #102B27 !important;
            background: #102B27 !important;
            border: 1px dashed rgba(93, 229, 170, 0.45) !important;
            border-radius: 12px !important;
            color: #EFF8F3 !important;
        }
        [data-testid="stFileUploaderDropzone"] > div,
        [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] svg {
            background-color: transparent !important;
            color: #EFF8F3 !important;
            fill: #5DE5AA !important;
        }
        [data-testid="stFileUploaderDropzone"] small {
            color: #91B7A6 !important;
        }
        [data-testid="stFileUploaderDropzone"] button {
            background-color: #142E29 !important;
            background: #142E29 !important;
            color: #5DE5AA !important;
            border: 1px solid #36D69B !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
        }
        [data-testid="stFileUploaderDropzone"] button:hover {
            background-color: #36D69B !important;
            color: #102B27 !important;
        }

        /* Dark Industrial Table Styling */
        .gadour-table-wrap {
            overflow-x: auto;
            background: #102B27;
            border: 1px solid rgba(93, 229, 170, 0.28);
            border-radius: 12px;
            padding: 6px;
            margin-bottom: 12px;
        }
        .gadour-table-wrap table {
            width: 100%;
            border-collapse: collapse;
            background: #102B27 !important;
            color: #EFF8F3 !important;
            font-size: 0.84rem;
        }
        .gadour-table-wrap thead th {
            background: #142E29 !important;
            color: #5DE5AA !important;
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.75rem !important;
            text-transform: uppercase !important;
            letter-spacing: 0.05em !important;
            padding: 9px 11px !important;
            border-bottom: 1px solid rgba(93, 229, 170, 0.25) !important;
            text-align: left !important;
        }
        .gadour-table-wrap tbody td {
            background: #102B27 !important;
            color: #EFF8F3 !important;
            padding: 8px 11px !important;
            border-bottom: 1px solid rgba(145, 183, 166, 0.14) !important;
        }
        .gadour-table-wrap tbody tr:hover td {
            background: #142E29 !important;
        }

        /* Primary Industrial Buttons */
        div.stButton > button,
        div.stFormSubmitButton > button {
            background: linear-gradient(135deg, #36D69B 0%, #22B57F 100%) !important;
            color: #102B27 !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            font-size: 0.8rem !important;
            letter-spacing: 0.05em !important;
            text-transform: uppercase !important;
            transition: all 0.2s ease !important;
        }
        div.stButton > button:hover,
        div.stFormSubmitButton > button:hover {
            background: linear-gradient(135deg, #5DE5AA 0%, #36D69B 100%) !important;
            color: #102B27 !important;
            transform: translateY(-1px);
        }

        [data-testid="stAlert"] {
            background-color: #102B27 !important;
            color: var(--text-primary) !important;
            border: 1px solid var(--accent-emerald) !important;
            border-radius: 10px !important;
        }
        [data-testid="stAlert"] * {
            color: var(--text-primary) !important;
        }

        @media (max-width: 768px) {
            .cmd-header {
                padding: 12px 14px;
            }
            .cmd-title {
                font-size: 0.95rem;
            }
        }
    </style>
    """
