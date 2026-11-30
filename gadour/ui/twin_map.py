"""Carte SVG 'digital twin' de l'atelier : 6 postes, corridor de livraison et deux robots animés."""


def build_twin_map_html(info_m: str) -> str:
    """Retourne le HTML de la carte. `info_m` est la ligne de statut affichée au-dessus de la carte."""
    robot_svg_inner = (
        '<rect x="-8" y="-10" width="16" height="8.5" rx="2.5" fill="#102B27" stroke="#5DE5AA" stroke-width="1.5"/>'
        '<line x1="0" y1="-10" x2="0" y2="-14.5" stroke="#5DE5AA" stroke-width="1.5"/>'
        '<circle cx="0" cy="-16" r="2" fill="#36D69B"/>'
        '<circle cx="-3" cy="-6" r="1.5" fill="#5DE5AA"/>'
        '<circle cx="3" cy="-6" r="1.5" fill="#5DE5AA"/>'
        '<rect x="-9.5" y="-1" width="19" height="10" rx="3" fill="#36D69B" stroke="#102B27" stroke-width="1.4"/>'
        '<rect x="-5" y="1.5" width="10" height="3.2" rx="1" fill="#102B27"/>'
        '<circle cx="-6" cy="11" r="2.6" fill="#102B27" stroke="#5DE5AA" stroke-width="1.1"/>'
        '<circle cx="6" cy="11" r="2.6" fill="#102B27" stroke="#5DE5AA" stroke-width="1.1"/>'
    )

    ws_cards = [
        (32, 22, 250, 96, "WS-01 • STOCK", "Outils & Pieces", 157, 132),
        (325, 22, 250, 96, "WS-02 • CNC", "Usinage Atelier", 450, 132),
        (618, 22, 250, 96, "WS-03 • STATION A", "Assemblage Principal", 743, 132),
        (32, 252, 250, 96, "WS-04 • BASE", "Charge & Dock Robots", 157, 238),
        (325, 252, 250, 96, "WS-05 • STATION B", "Ligne Secondaire", 450, 238),
        (618, 252, 250, 96, "WS-06 • MAINT", "Diagnostic & Controle", 743, 238),
    ]

    ws_svg = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#142E29" stroke="#36D69B" stroke-width="1.8"/>'
        f'<text x="{x + w/2}" y="{y + 34}" text-anchor="middle" fill="#5DE5AA" font-size="12.5" font-weight="800">{title}</text>'
        f'<text x="{x + w/2}" y="{y + 58}" text-anchor="middle" fill="#EFF8F3" font-size="11">{sub}</text>'
        f'<text x="{x + w/2}" y="{y + 78}" text-anchor="middle" fill="#91B7A6" font-size="9.5">ZONE INTERNE PROTEGEE</text>'
        f'<circle cx="{px}" cy="{py}" r="5.5" fill="#E6B653" stroke="#102B27" stroke-width="1.5"/>'
        f'<text x="{px}" y="{py + (15 if py < 185 else -8)}" text-anchor="middle" fill="#102B27" font-size="8.5" font-weight="800">DROP-OFF</text>'
        for (x, y, w, h, title, sub, px, py) in ws_cards
    )

    corridor_svg = (
        '<rect x="32" y="152" width="836" height="66" rx="10" fill="#102B27" stroke="#36D69B" stroke-width="1.5"/>'
        '<text x="450" y="189" text-anchor="middle" fill="#5DE5AA" font-size="11" font-weight="800" opacity="0.55">MAIN DELIVERY CORRIDOR — CLEAR PATH</text>'
        '<path id="clear_path_1" d="M 157 185 L 157 132 L 157 185 L 450 185 L 450 132 L 450 185 L 743 185 L 743 132 L 743 185 L 743 238 L 743 185 L 450 185 L 450 238 L 450 185 L 157 185 L 157 238 L 157 185 Z" fill="none" stroke="#5DE5AA" stroke-width="2.6" stroke-dasharray="10,6"/>'
        '<path id="clear_path_2" d="M 743 185 L 450 185 L 157 185 L 157 238 L 157 185 L 450 185 L 450 238 L 450 185 L 743 185 L 743 238 L 743 185" fill="none" stroke="#36D69B" stroke-width="1.8" stroke-dasharray="5,7" opacity="0.85"/>'
    )

    return (
        '<div class="cmd-card">'
        '<div class="cmd-card-header" style="color:#EFF8F3;border-bottom-color:rgba(93,229,170,0.22);"><span>DIGITAL TWIN — CLEAR CORRIDOR &amp; DROP-OFF POINTS</span><span class="cmd-card-badge">6 STATIONS • SAFE PATH</span></div>'
        f'<div style="font-size:0.82rem;font-weight:600;color:#5DE5AA;font-family:\'JetBrains Mono\',monospace;margin-bottom:10px;">{info_m}</div>'
        '<svg viewBox="0 0 900 370" width="100%" style="background:#c3e0db;border:1px solid rgba(16,43,39,0.35);border-radius:10px;">'
        '<rect x="8" y="8" width="884" height="354" rx="10" fill="#d4ece8" stroke="#102B27" stroke-width="1.8"/>'
        f"{corridor_svg}"
        f"{ws_svg}"
        '<g>'
        f"{robot_svg_inner}"
        '<text x="0" y="21" text-anchor="middle" fill="#102B27" font-size="8.5" font-weight="800" style="paint-order:stroke;stroke:#EFF8F3;stroke-width:2.5px;">GADOUR-01</text>'
        '<animateMotion dur="18s" repeatCount="indefinite">'
        '<mpath href="#clear_path_1"/>'
        "</animateMotion>"
        "</g>"
        '<g>'
        f"{robot_svg_inner}"
        '<text x="0" y="21" text-anchor="middle" fill="#102B27" font-size="8.5" font-weight="800" style="paint-order:stroke;stroke:#EFF8F3;stroke-width:2.5px;">GADOUR-02</text>'
        '<animateMotion dur="22s" repeatCount="indefinite">'
        '<mpath href="#clear_path_2"/>'
        "</animateMotion>"
        "</g>"
        "</svg>"
        "</div>"
    )
