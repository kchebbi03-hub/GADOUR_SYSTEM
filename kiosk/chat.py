"""Assistant GADOUR côté worker : réponses par mots-clés (stock, commandes, panne) et persistance chat."""
import pandas as pd

from gadour.db import exec_sql, load_df


def save_chat_message(speaker: str, message: str, context_type: str = "Kiosk Chat") -> None:
    """Enregistre un message de chat dans la table partagée voice_interactions."""
    clean_spk = str(speaker or "").strip()
    clean_msg = str(message or "").strip()
    clean_ctx = str(context_type or "Kiosk Chat").strip()
    if not clean_spk or not clean_msg:
        return
    exec_sql(
        "INSERT INTO voice_interactions (speaker, message, context_type) VALUES (?, ?, ?)",
        (clean_spk, clean_msg, clean_ctx),
    )


def gadour_chat_reply(prompt_text: str, w_info: dict, df_cat: pd.DataFrame) -> str:
    """Génère une réponse simple selon les mots-clés du message (texte en darija/français)."""
    txt = prompt_text.lower().strip()
    if any(k in txt for k in ["stock", "outil", "disponible", "dispo"]):
        if df_cat.empty:
            return "Ma fammech outils m-sajjlin fil catalogue taw."
        lignes = [
            f"• {r['nom']} : {int(r['quantite'])} ({r['disponibilite']})"
            for _, r in df_cat.head(6).iterrows()
        ]
        return "État du stock :\n" + "\n".join(lignes)
    if any(k in txt for k in ["commande", "order", "livraison", "statut"]):
        df_o = load_df(
            "SELECT id, tool_requested, quantity, status FROM tool_requests WHERE operator_name = ? ORDER BY id DESC LIMIT 4",
            (w_info["nom"],),
        )
        if df_o.empty:
            return f"Ma 3andekch commandes m-sajjlin b-esem {w_info['nom']}."
        lignes = [
            f"• #{r['id']} {r['tool_requested']} (x{r['quantity']}) -> {r['status']}"
            for _, r in df_o.iterrows()
        ]
        return "Dernières commandes :\n" + "\n".join(lignes)
    if any(k in txt for k in ["panne", "ticket", "machine", "erreur"]):
        return f"T-najem t-3addi ticket panne men page '🛠️ Signaler Panne' l-station {w_info['workstation']}."
    return (
        f"Ahla {w_info['nom']} ({w_info['workstation']}) ! N-najem n-3awnek 3la : "
        "l'état du stock ('stock'), commandes mta3ek ('commandes'), walla signalement panne ('panne')."
    )