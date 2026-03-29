"""
project_manager.py — CRUD de projetos.
Cria pastas, calcula próximo ID, lista e deleta projetos.
"""

import os
import shutil
from datetime import datetime
from modulos.core.constants import MEDIA_DIR, PROJECT_SUBFOLDERS
from modulos.core import config_manager


def get_next_id():
    """
    Calcula o próximo ID baseado nas pastas existentes em media/.
    Retorna string com zero-padding de 2 dígitos: '00', '01', '02', ...
    """
    config = config_manager.load_config()

    # Verificar também as pastas existentes para robustez
    existing_ids = set()
    if os.path.exists(MEDIA_DIR):
        for name in os.listdir(MEDIA_DIR):
            full_path = os.path.join(MEDIA_DIR, name)
            if os.path.isdir(full_path) and name.isdigit():
                existing_ids.add(int(name))

    # Considerar o next_id do config e as pastas existentes
    next_from_config = config.get("next_id", 0)
    next_from_folders = max(existing_ids) + 1 if existing_ids else 0
    next_id = max(next_from_config, next_from_folders)

    return f"{next_id:02d}"


def create_project(playlist_url, playlist_title, items):
    """
    Cria um novo projeto:
    1. Calcula o próximo ID
    2. Cria a pasta + subpastas (originalaudios, videos, mp3)
    3. Cria o XX.json com metadados
    4. Atualiza o config.json global
    Retorna o project_id criado.
    """
    project_id = get_next_id()
    project_dir = os.path.join(MEDIA_DIR, project_id)

    # Criar pasta principal e subpastas
    os.makedirs(project_dir, exist_ok=True)
    for subfolder in PROJECT_SUBFOLDERS:
        os.makedirs(os.path.join(project_dir, subfolder), exist_ok=True)

    # Criar dados do projeto
    project_data = {
        "id": project_id,
        "playlist_url": playlist_url,
        "playlist_title": playlist_title,
        "created_at": datetime.now().isoformat(),
        "items": []
    }

    # Adicionar itens (vídeos da playlist)
    for i, item in enumerate(items):
        project_data["items"].append({
            "index": i,
            "video_id": item.get("video_id", ""),
            "title": item.get("title", f"Video {i}"),
            "duration": item.get("duration", "0:00"),
            "url": item.get("url", ""),
            "audio_downloaded": False,
            "video_downloaded": False,
            "audio_original_file": None,
            "video_file": None,
            "mp3_converted": False,
            "mp3_file": None,
        })

    # Salvar JSON do projeto
    config_manager.save_project(project_id, project_data)

    # Atualizar config global
    config = config_manager.load_config()
    config["projects"].append({
        "id": project_id,
        "playlist_url": playlist_url,
        "playlist_title": playlist_title,
        "total_videos": len(items),
        "created_at": project_data["created_at"],
        "status": "created",
    })
    config["next_id"] = int(project_id) + 1
    config_manager.save_config(config)

    return project_id


def list_projects():
    """Retorna lista de projetos do config.json."""
    config = config_manager.load_config()
    return config.get("projects", [])


def get_project(project_id):
    """Retorna os dados completos de um projeto."""
    return config_manager.load_project(project_id)


def update_project_item(project_id, item_index, updates):
    """
    Atualiza campos de um item específico no projeto.
    updates: dict com campos a atualizar (ex: {'audio_downloaded': True, 'audio_original_file': '...'})
    """
    data = config_manager.load_project(project_id)
    if data and 0 <= item_index < len(data["items"]):
        data["items"][item_index].update(updates)
        config_manager.save_project(project_id, data)
        return True
    return False


def update_project_status(project_id, status):
    """Atualiza o status do projeto no config.json global."""
    config = config_manager.load_config()
    for proj in config["projects"]:
        if proj["id"] == project_id:
            proj["status"] = status
            break
    config_manager.save_config(config)


def delete_project(project_id):
    """Remove a pasta do projeto e a entrada no config.json."""
    project_dir = os.path.join(MEDIA_DIR, project_id)
    if os.path.exists(project_dir):
        shutil.rmtree(project_dir)

    config = config_manager.load_config()
    config["projects"] = [p for p in config["projects"] if p["id"] != project_id]
    config_manager.save_config(config)


def get_unconverted_audios(project_id):
    """Retorna lista de itens que têm áudio baixado mas não convertido para MP3."""
    data = config_manager.load_project(project_id)
    if not data:
        return []

    unconverted = []
    for item in data["items"]:
        if item.get("audio_downloaded") and not item.get("mp3_converted"):
            unconverted.append(item)
    return unconverted


def get_project_path(project_id):
    """Retorna o caminho absoluto da pasta do projeto."""
    return os.path.join(MEDIA_DIR, project_id)
