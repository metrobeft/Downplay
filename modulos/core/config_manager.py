"""
config_manager.py — Leitura e escrita dos arquivos JSON de configuração.
Gerencia config.json (global) e XX.json (por projeto).
"""

import json
import os
from modulos.core.constants import MEDIA_DIR, CONFIG_FILE


def _ensure_media_dir():
    """Garante que a pasta media/ existe."""
    os.makedirs(MEDIA_DIR, exist_ok=True)


def load_config():
    """
    Lê o config.json global.
    Retorna dict com a estrutura padrão se o arquivo não existir ou estiver vazio.
    """
    _ensure_media_dir()
    default = {"projects": [], "next_id": 0}

    if not os.path.exists(CONFIG_FILE):
        save_config(default)
        return default

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                save_config(default)
                return default
            data = json.loads(content)
            # Garantir campos obrigatórios
            if "projects" not in data:
                data["projects"] = []
            if "next_id" not in data:
                data["next_id"] = 0
            return data
    except (json.JSONDecodeError, IOError):
        save_config(default)
        return default


def save_config(data):
    """Escreve o config.json global."""
    _ensure_media_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_project(project_id):
    """
    Lê o XX.json de um projeto específico.
    Retorna dict ou None se não existir.
    """
    project_dir = os.path.join(MEDIA_DIR, project_id)
    json_file = os.path.join(project_dir, f"{project_id}.json")

    if not os.path.exists(json_file):
        return None

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return None
            return json.loads(content)
    except (json.JSONDecodeError, IOError):
        return None


def save_project(project_id, data):
    """Escreve o XX.json de um projeto específico."""
    project_dir = os.path.join(MEDIA_DIR, project_id)
    os.makedirs(project_dir, exist_ok=True)
    json_file = os.path.join(project_dir, f"{project_id}.json")

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
