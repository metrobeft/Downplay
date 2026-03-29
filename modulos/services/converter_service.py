"""
converter_service.py — Conversão de áudios para MP3 usando pydub/ffmpeg.
"""

import os
import threading
import subprocess
import shutil
from functools import lru_cache


@lru_cache(maxsize=1)
def get_ffmpeg_executable():
    """
    Localiza o executável do ffmpeg no Windows (ou PATH).
    Retorna caminho absoluto do executável ou None.
    """
    # 1) PATH do sistema
    in_path = shutil.which("ffmpeg")
    if in_path and os.path.isfile(in_path):
        return in_path

    # 2) Locais comuns em instalações locais
    localappdata = os.environ.get("LOCALAPPDATA", "")
    program_files = os.environ.get("PROGRAMFILES", r"C:\Program Files")
    program_files_x86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
    user_profile = os.environ.get("USERPROFILE", "")

    candidates = [
        # Caminho já usado no projeto para ffmpegio downloader
        os.path.join(localappdata, "ffmpegio", "ffmpeg-downloader", "ffmpeg", "bin", "ffmpeg.exe"),
        # Winget / builds manuais
        os.path.join(localappdata, "Microsoft", "WinGet", "Packages"),
        # Chocolatey
        r"C:\ProgramData\chocolatey\bin\ffmpeg.exe",
        # Scoop
        os.path.join(user_profile, "scoop", "apps", "ffmpeg", "current", "bin", "ffmpeg.exe"),
        # Instalações comuns
        os.path.join(program_files, "ffmpeg", "bin", "ffmpeg.exe"),
        os.path.join(program_files_x86, "ffmpeg", "bin", "ffmpeg.exe"),
        r"C:\ffmpeg\bin\ffmpeg.exe",
    ]

    for path in candidates:
        if path.lower().endswith("ffmpeg.exe"):
            if os.path.isfile(path):
                return path
            continue

        # Caso especial do diretório do Winget: varrer poucos níveis
        if os.path.isdir(path):
            for root, _, files in os.walk(path):
                if "ffmpeg.exe" in files:
                    return os.path.join(root, "ffmpeg.exe")

    return None


def check_ffmpeg():
    """Verifica se o FFmpeg está disponível no sistema."""
    try:
        ffmpeg_exec = get_ffmpeg_executable()
        if not ffmpeg_exec:
            return False

        result = subprocess.run(
            [ffmpeg_exec, "-version"],
            capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def convert_to_mp3(input_path, output_path, bitrate="320k", progress_callback=None):
    """
    Converte um arquivo de áudio para MP3 usando ffmpeg diretamente.
    Retorna True se sucesso, False se erro.
    """
    if not os.path.exists(input_path):
        if progress_callback:
            progress_callback(f"✗ Arquivo não encontrado: {os.path.basename(input_path)}")
        return False

    try:
        ffmpeg_exec = get_ffmpeg_executable()
        if not ffmpeg_exec:
            if progress_callback:
                progress_callback("✗ FFmpeg não encontrado. Instale o FFmpeg ou adicione ao PATH")
            return False

        if progress_callback:
            progress_callback(f"🔄 Convertendo: {os.path.basename(input_path)}")

        # Criar diretório de saída se não existir
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Usar ffmpeg diretamente para conversão
        cmd = [
            ffmpeg_exec, "-y",    # Sobrescrever sem perguntar
            "-i", input_path,      # Arquivo de entrada
            "-vn",                 # Sem vídeo
            "-acodec", "libmp3lame",
            "-ab", bitrate,
            "-ar", "44100",        # Sample rate
            "-ac", "2",            # Stereo
            output_path
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 min timeout
        )

        if result.returncode == 0:
            if progress_callback:
                progress_callback(f"✓ Convertido: {os.path.basename(output_path)}")
            return True
        else:
            if progress_callback:
                progress_callback(f"✗ Erro na conversão: {result.stderr[:100]}")
            return False

    except subprocess.TimeoutExpired:
        if progress_callback:
            progress_callback(f"✗ Timeout na conversão de {os.path.basename(input_path)}")
        return False
    except Exception as e:
        if progress_callback:
            progress_callback(f"✗ Erro: {str(e)[:80]}")
        return False


def batch_convert(file_list, output_dir, bitrate="320k", progress_callback=None, done_callback=None):
    """
    Converte múltiplos arquivos de áudio para MP3.
    file_list: lista de caminhos absolutos dos arquivos de entrada
    output_dir: pasta de destino dos mp3
    Retorna lista de tuplas (input_path, output_path, success)
    """
    os.makedirs(output_dir, exist_ok=True)
    results = []

    total = len(file_list)
    for i, input_path in enumerate(file_list):
        basename = os.path.splitext(os.path.basename(input_path))[0]
        output_path = os.path.join(output_dir, f"{basename}.mp3")

        if progress_callback:
            progress_callback(f"[{i + 1}/{total}] Convertendo...")

        success = convert_to_mp3(input_path, output_path, bitrate, progress_callback)
        results.append((input_path, output_path, success))

    if progress_callback:
        successes = sum(1 for _, _, s in results if s)
        progress_callback(f"✓ Conversão completa: {successes}/{total} arquivos")

    if done_callback:
        done_callback(results)

    return results


def batch_convert_async(file_list, output_dir, bitrate="320k",
                        progress_callback=None, done_callback=None):
    """Executa batch_convert em thread separada."""
    def _worker():
        batch_convert(file_list, output_dir, bitrate, progress_callback, done_callback)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    return t
