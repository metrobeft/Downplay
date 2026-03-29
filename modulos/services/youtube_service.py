"""
youtube_service.py — Wrapper do yt-dlp para listagem e download de playlists.
Todas as operações pesadas rodam em threads separadas.
"""

import os
import re
import shutil
import threading
import yt_dlp


# ─── Regex para remover códigos ANSI ─────────────────────────────
_ANSI_RE = re.compile(r'\x1b\[[0-9;]*m')


def _strip_ansi(text):
    """Remove códigos de cor ANSI de uma string."""
    return _ANSI_RE.sub('', text)


def _has_ffmpeg():
    """Verifica se ffmpeg está disponível localmente ou no PATH."""
    if _get_ffmpeg_location():
        return True
    return shutil.which("ffmpeg") is not None


def _resolve_video_url(entry):
    """
    Retorna uma URL válida de vídeo para o item da playlist.
    yt-dlp com extract_flat pode retornar apenas o ID em entry["url"].
    """
    if not entry:
        return ""

    video_id = (entry.get("id") or "").strip()
    raw_url = (entry.get("url") or "").strip()

    if raw_url.startswith(("http://", "https://")):
        return raw_url

    if raw_url:
        # Em playlists "flat", entry["url"] costuma ser apenas o ID.
        return f"https://www.youtube.com/watch?v={raw_url}"

    if video_id:
        return f"https://www.youtube.com/watch?v={video_id}"

    return ""


def _resolve_downloaded_file(info, ydl, hook_filename):
    """
    Tenta encontrar o arquivo final baixado em múltiplas fontes do yt-dlp.
    Retorna caminho existente ou None.
    """
    candidates = []

    if hook_filename:
        candidates.append(hook_filename)

    if isinstance(info, dict):
        for key in ("_filename", "filepath", "filename"):
            value = info.get(key)
            if value:
                candidates.append(value)

    try:
        prepared = ydl.prepare_filename(info)
        if prepared:
            candidates.append(prepared)
    except Exception:
        pass

    for path in candidates:
        if path and os.path.exists(path):
            return path

    return None


def fetch_playlist(url, progress_callback=None):
    """
    Lista todos os vídeos de uma playlist do YouTube.
    Retorna dict com:
        - title: título da playlist
        - items: lista de dicts com video_id, title, duration, url
    """
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "force_generic_extractor": False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        if info is None:
            return {"title": "Erro", "items": []}

        playlist_title = info.get("title", "Playlist Sem Nome")
        entries = info.get("entries", [])

        items = []
        for i, entry in enumerate(entries):
            if entry is None:
                continue

            # Formatar duração
            duration_secs = entry.get("duration")
            if duration_secs:
                minutes = int(duration_secs) // 60
                seconds = int(duration_secs) % 60
                duration_str = f"{minutes}:{seconds:02d}"
            else:
                duration_str = "—"

            video_id = entry.get("id", "")
            video_url = _resolve_video_url(entry)

            items.append({
                "index": i,
                "video_id": video_id,
                "title": entry.get("title", f"Vídeo {i + 1}"),
                "duration": duration_str,
                "url": video_url,
            })

            if progress_callback:
                progress_callback(f"Listando: {i + 1}/{len(entries)}")

        return {
            "title": playlist_title,
            "items": items,
        }

    except Exception as e:
        return {"title": "Erro", "items": [], "error": str(e)}


def _sanitize_filename(name):
    """Remove caracteres inválidos do nome de arquivo."""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = name.strip('. ')
    if len(name) > 100:
        name = name[:100]
    return name or "sem_titulo"


def _get_ffmpeg_location():
    """Retorna o caminho do ffmpeg se encontrado."""
    # Verificar localizações conhecidas
    known_paths = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), 
                     "ffmpegio", "ffmpeg-downloader", "ffmpeg", "bin"),
    ]
    for path in known_paths:
        if os.path.exists(os.path.join(path, "ffmpeg.exe")):
            return path
    return None


def download_audio(video_url, output_dir, filename_prefix="", progress_callback=None):
    """
    Baixa apenas o áudio de um vídeo.
    Retorna o caminho do arquivo baixado ou None em caso de erro.
    """
    downloaded_file = [None]
    if not video_url:
        if progress_callback:
            progress_callback("✗ Erro: URL do vídeo inválida")
        return None

    def progress_hook(d):
        if d["status"] == "downloading":
            percent = _strip_ansi(d.get("_percent_str", "?%")).strip()
            speed = _strip_ansi(d.get("_speed_str", "?")).strip()
            if progress_callback:
                progress_callback(f"⬇ Áudio: {percent} ({speed})")
        elif d["status"] == "finished":
            downloaded_file[0] = d.get("filename", "")
            if progress_callback:
                progress_callback("✓ Áudio baixado")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(output_dir, f"{filename_prefix}%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [progress_hook],
        "restrictfilenames": True,
        "no_color": True,
    }

    # Adicionar ffmpeg_location se disponível
    ffmpeg_path = _get_ffmpeg_location()
    if ffmpeg_path:
        ydl_opts["ffmpeg_location"] = ffmpeg_path

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            output_file = _resolve_downloaded_file(info, ydl, downloaded_file[0])
            if output_file:
                return output_file
            if progress_callback:
                progress_callback("✗ Erro: arquivo de áudio não foi salvo")
            return None
    except Exception as e:
        if progress_callback:
            progress_callback(f"✗ Erro: {_strip_ansi(str(e))[:80]}")
        return None


def download_video(video_url, output_dir, filename_prefix="", progress_callback=None):
    """
    Baixa o vídeo completo (com áudio).
    Retorna o caminho do arquivo baixado ou None em caso de erro.
    """
    downloaded_file = [None]
    if not video_url:
        if progress_callback:
            progress_callback("✗ Erro: URL do vídeo inválida")
        return None

    def progress_hook(d):
        if d["status"] == "downloading":
            percent = _strip_ansi(d.get("_percent_str", "?%")).strip()
            speed = _strip_ansi(d.get("_speed_str", "?")).strip()
            if progress_callback:
                progress_callback(f"⬇ Vídeo: {percent} ({speed})")
        elif d["status"] == "finished":
            downloaded_file[0] = d.get("filename", "")
            if progress_callback:
                progress_callback("✓ Vídeo baixado")

    ffmpeg_available = _has_ffmpeg()

    ydl_opts = {
        "outtmpl": os.path.join(output_dir, f"{filename_prefix}%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [progress_hook],
        "restrictfilenames": True,
        "no_color": True,
    }

    if ffmpeg_available:
        # Melhor qualidade (streams separados + merge)
        ydl_opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
        ydl_opts["merge_output_format"] = "mp4"
    else:
        # Fallback sem ffmpeg: baixar stream progressivo (áudio+vídeo no mesmo arquivo)
        ydl_opts["format"] = "best[ext=mp4][vcodec!=none][acodec!=none]/best[vcodec!=none][acodec!=none]/best"
        if progress_callback:
            progress_callback("⚠ FFmpeg não encontrado; usando download de vídeo sem mesclagem")

    # Adicionar ffmpeg_location se disponível localmente
    ffmpeg_path = _get_ffmpeg_location()
    if ffmpeg_path:
        ydl_opts["ffmpeg_location"] = ffmpeg_path

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            output_file = _resolve_downloaded_file(info, ydl, downloaded_file[0])
            if output_file:
                return output_file
            if progress_callback:
                progress_callback("✗ Erro: arquivo de vídeo não foi salvo")
            return None
    except Exception as e:
        if progress_callback:
            progress_callback(f"✗ Erro: {_strip_ansi(str(e))[:80]}")
        return None


def download_async(func, *args, callback_done=None, **kwargs):
    """
    Executa uma função de download em thread separada.
    callback_done(result) é chamado quando termina.
    """
    def _worker():
        result = func(*args, **kwargs)
        if callback_done:
            callback_done(result)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    return t
