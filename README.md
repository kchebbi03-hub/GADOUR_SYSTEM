# GADOUR — Industrial Intelligence Command Center

Tableau de bord industriel (Streamlit) et kiosk mobile pour les workers, avec une passerelle FastAPI
pour la flotte de robots de livraison d'outils.

- **Dashboard admin** (`app.py`) : aperçu & carte digitale, livraison d'outils, diagnostic de pannes,
  assistant IA & manuels, liste des outils, connexions & comptes workers.
- **Kiosk worker** (`worker_kiosk.py`) : connexion par compte, demande d'outils, signalement de panne, chat GADOUR.
- **Passerelle robot** (`main.py`) : API FastAPI exposant les tâches et leur statut.

## Prérequis

- Python 3.10+ (3.11 recommandé)
- Windows, macOS ou Linux

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Lancement

Le schéma et les tables sont créés automatiquement au premier lancement (`schema.sql`, `gadour.db`).

```powershell
# Dashboard admin
streamlit run app.py

# Kiosk worker (accessible depuis le téléphone sur le même réseau)
streamlit run worker_kiosk.py --server.address 0.0.0.0

# Passerelle robot
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Structure du projet

```
app.py                  Entrée admin : config de page, thème, navigation, routage
worker_kiosk.py         Entrée kiosk worker : connexion, commandes, pannes, chat
main.py                 API FastAPI de la flotte de robots
schema.sql              Schéma SQLite de référence
gadour/
  config.py             Chemins, postes de travail, seed des comptes workers
  db.py                 Connexion SQLite (WAL), load_df / exec_sql, synchronisation, initialisation
  services/
    workers.py          Normalisation des statuts et enregistrement des connexions admin
    tools.py            Création de commande et décrémentation du stock
  ui/
    styles.py           Thème CSS admin
    filters.py          Filtre d'historique par plage de dates
    tables.py           Tableaux sombres et badges priorité/statut
    header.py           Bandeau de commande global
    twin_map.py         Carte SVG « digital twin » de l'atelier
  views/                Une page par fichier (p1 … p6), appelées par app.py
kiosk/
  styles.py             Thème CSS du kiosk
  chat.py               Réponses de l'assistant worker (mots-clés)
  sessions.py           Tables kiosk, connexion/déconnexion multi-appareils, watcher live
```

Le dossier des pages est nommé `views/` pour éviter que Streamlit ne le détecte comme navigation multipage
en plus de la barre latérale.

## Données et sécurité

- `gadour.db` est créé localement et **n'est pas versionné** (il contient des comptes).
- Les mots de passe des comptes de démonstration (`WORKERS_ACCOUNTS_SEED` dans `gadour/config.py`)
  sont **en clair**. À remplacer par des hachages avant tout déploiement réel.
- Les manuels PDF placés dans `manuals/` ne sont pas versionnés.

## État connu

- **Assistant RAG** : la page 4 importe un module `rag.GadourRAG` (`rag.py`) qui n'est pas inclus dans ce dépôt.
  Sans ce module, la page affiche « Moteur rag.py non chargé » et le reste de l'application fonctionne.
- La carte digitale et le thème utilisent une police Google Fonts (connexion internet requise pour le rendu exact).
