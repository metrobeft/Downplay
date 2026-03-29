"""
constants.py — Constantes globais do Downplay.
Caminhos, paleta de cores, dimensões da janela.
"""

import os

# ─── Caminhos Base ────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MEDIA_DIR = os.path.join(BASE_DIR, "media")
CONFIG_FILE = os.path.join(MEDIA_DIR, "config.json")

# ─── Subpastas de Projeto ────────────────────────────────────────
PROJECT_SUBFOLDERS = ["originalaudios", "videos", "mp3"]

# ─── Aplicação ────────────────────────────────────────────────────
APP_TITLE = "Downplay — YouTube Playlist Downloader"
APP_SIZE = (1280, 780)
APP_MIN_SIZE = (760, 520)

# ─── Paleta de Cores (Dark Mode) ─────────────────────────────────
COLORS = {
    "bg_primary":     "#0d1117",
    "bg_sidebar":     "#161b22",
    "bg_card":        "#1c2333",
    "bg_input":       "#0d1117",
    "bg_hover":       "#21262d",

    "accent":         "#7c3aed",
    "accent_hover":   "#6d28d9",
    "accent_light":   "#a78bfa",

    "success":        "#10b981",
    "success_dark":   "#059669",
    "warning":        "#f59e0b",
    "error":          "#ef4444",

    "text_primary":   "#e6edf3",
    "text_secondary": "#8b949e",
    "text_muted":     "#484f58",

    "border":         "#30363d",
    "border_light":   "#3d444d",

    "scrollbar":      "#484f58",
    "selection":      "#1a1a2e",
}

# ─── Fontes ───────────────────────────────────────────────────────
FONTS = {
    "title":      ("Segoe UI", 22, "bold"),
    "subtitle":   ("Segoe UI", 16, "bold"),
    "heading":    ("Segoe UI", 14, "bold"),
    "body":       ("Segoe UI", 13),
    "body_bold":  ("Segoe UI", 13, "bold"),
    "small":      ("Segoe UI", 11),
    "small_bold": ("Segoe UI", 11, "bold"),
    "mono":       ("Consolas", 12),
    "mono_small": ("Consolas", 10),
    "icon":       ("Segoe UI Emoji", 16),
    "icon_large": ("Segoe UI Emoji", 22),
}

# ─── Sidebar ──────────────────────────────────────────────────────
SIDEBAR_WIDTH = 200
SIDEBAR_ITEMS = [
    {"id": "download",  "label": "Novo Download",  "icon": "📥"},
    {"id": "projects",  "label": "Projetos",       "icon": "📂"},
    {"id": "converter", "label": "Conversor MP3",   "icon": "🔄"},
]
