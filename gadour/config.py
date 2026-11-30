"""Constantes partagées : chemins du projet et référentiels (postes, comptes workers)."""
import os

PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(PACKAGE_DIR)

DB_PATH = os.path.join(BASE_DIR, "gadour.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")
MANUALS_DIR = os.path.join(BASE_DIR, "manuals")

WORKSTATIONS_LIST: list[str] = [
    "WS-01 • STOCK",
    "WS-02 • CNC",
    "WS-03 • STATION A",
    "WS-04 • BASE",
    "WS-05 • STATION B",
    "WS-06 • MAINT",
]

# (worker_id, nom, passe, workstation, statut) — seed initial, ignoré si le compte existe déjà.
# ATTENTION : mots de passe en clair pour le démo ; à remplacer avant tout usage réel.
WORKERS_ACCOUNTS_SEED: list[tuple[str, str, str, str, str]] = [
    ("WK-101", "Yassine", "pass101", "WS-03 • STATION A", "DÉCONNECTÉ"),
    ("WK-102", "Meriem", "pass102", "WS-05 • STATION B", "DÉCONNECTÉ"),
    ("WK-103", "Bilel", "pass103", "WS-02 • CNC", "DÉCONNECTÉ"),
    ("WK-104", "Salma", "pass104", "WS-01 • STOCK", "DÉCONNECTÉ"),
    ("WK-105", "Hichem", "pass105", "WS-06 • MAINT", "DÉCONNECTÉ"),
]
