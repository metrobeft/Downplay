"""
app.py — Janela principal do Downplay.
Gerencia a sidebar, área de conteúdo e troca de views.
Orquestra todos os componentes GUI.
"""

import os
import threading
import customtkinter as ctk
from modulos.core.constants import (
    COLORS, FONTS, APP_TITLE, APP_SIZE, APP_MIN_SIZE, MEDIA_DIR
)
from modulos.core import project_manager, config_manager
from modulos.services import youtube_service
from modulos.gui.components.sidebar import Sidebar
from modulos.gui.components.url_input import UrlInput
from modulos.gui.components.video_list import VideoList
from modulos.gui.components.download_options import DownloadOptions
from modulos.gui.components.progress_panel import ProgressPanel
from modulos.gui.components.project_browser import ProjectBrowser
from modulos.gui.components.converter_panel import ConverterPanel
from modulos.gui.components.status_bar import StatusBar


class App(ctk.CTk):
    """Janela principal do Downplay."""

    def __init__(self):
        super().__init__()

        # ─── Configuração da Janela ──────────────
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title(APP_TITLE)
        self.geometry(f"{APP_SIZE[0]}x{APP_SIZE[1]}")
        self.minsize(*APP_MIN_SIZE)
        self.configure(fg_color=COLORS["bg_primary"])

        # Centralizar na tela
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (APP_SIZE[0] // 2)
        y = (self.winfo_screenheight() // 2) - (APP_SIZE[1] // 2)
        self.geometry(f"+{x}+{y}")

        # ─── Estado da aplicação ─────────────────
        self._playlist_data = None  # Dados da playlist listada
        self._current_project_id = None
        self._current_view = "download"
        self._download_bottom_compact = False

        # ─── Garantir estrutura de pastas ────────
        os.makedirs(MEDIA_DIR, exist_ok=True)
        config_manager.load_config()  # Inicializa se vazio

        # ─── Construir Interface ─────────────────
        self._build()

    def _build(self):
        """Constrói toda a interface principal."""

        # ─── Layout principal ─────────────────────
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)

        # ─── Sidebar ─────────────────────────────
        self.sidebar = Sidebar(
            self.main_container,
            on_navigate=self._on_navigate,
        )
        self.sidebar.pack(side="left", fill="y")

        # ─── Separador vertical ───────────────────
        sep = ctk.CTkFrame(
            self.main_container,
            width=1,
            fg_color=COLORS["border"],
        )
        sep.pack(side="left", fill="y")

        # ─── Área de conteúdo ─────────────────────
        self.content_area = ctk.CTkFrame(
            self.main_container,
            fg_color=COLORS["bg_primary"],
            corner_radius=0,
        )
        self.content_area.pack(side="left", fill="both", expand=True)

        # ─── Status Bar ──────────────────────────
        self.status_bar = StatusBar(self)
        self.status_bar.pack(side="bottom", fill="x")

        # ─── Criar Views ─────────────────────────
        self._views = {}
        self._create_download_view()
        self._create_projects_view()
        self._create_converter_view()

        # Mostrar view inicial
        self._show_view("download")
        self.bind("<Configure>", self._on_window_resize)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # VIEWS
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _create_download_view(self):
        """Cria a view de Novo Download."""
        view = ctk.CTkFrame(self.content_area, fg_color="transparent")

        # Padding geral
        self.download_padded = ctk.CTkFrame(view, fg_color="transparent")
        self.download_padded.pack(fill="both", expand=True, padx=24, pady=20)

        # Título da view
        view_title = ctk.CTkLabel(
            self.download_padded,
            text="📥  Novo Download",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        view_title.pack(fill="x", pady=(0, 20))
        self.download_view_title = view_title

        # URL Input
        self.url_input = UrlInput(self.download_padded, on_fetch=self._on_fetch_playlist)
        self.url_input.pack(fill="x", pady=(0, 16))

        # Video List
        self.video_list = VideoList(self.download_padded)
        self.video_list.pack(fill="both", expand=True, pady=(0, 16))

        # Painel inferior: Options + Progress
        self.download_bottom = ctk.CTkFrame(self.download_padded, fg_color="transparent")
        self.download_bottom.pack(fill="x")

        self.download_opts = DownloadOptions(
            self.download_bottom,
            on_download=self._on_start_download,
        )
        self.download_opts.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.progress = ProgressPanel(self.download_bottom)
        self.progress.pack(side="right", fill="both", expand=True, padx=(8, 0))

        self._views["download"] = view

    def _create_projects_view(self):
        """Cria a view de Projetos."""
        view = ctk.CTkFrame(self.content_area, fg_color="transparent")

        self.projects_padded = ctk.CTkFrame(view, fg_color="transparent")
        self.projects_padded.pack(fill="both", expand=True, padx=24, pady=20)

        view_title = ctk.CTkLabel(
            self.projects_padded,
            text="📂  Projetos",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        view_title.pack(fill="x", pady=(0, 20))

        self.project_browser = ProjectBrowser(
            self.projects_padded,
            on_status_update=self._update_status,
        )
        self.project_browser.pack(fill="both", expand=True)

        self._views["projects"] = view

    def _create_converter_view(self):
        """Cria a view de Conversor."""
        view = ctk.CTkFrame(self.content_area, fg_color="transparent")

        self.converter_padded = ctk.CTkFrame(view, fg_color="transparent")
        self.converter_padded.pack(fill="both", expand=True, padx=24, pady=20)

        view_title = ctk.CTkLabel(
            self.converter_padded,
            text="🔄  Conversor de Áudio",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        view_title.pack(fill="x", pady=(0, 20))

        self.converter = ConverterPanel(
            self.converter_padded,
            on_status_update=self._update_status,
        )
        self.converter.pack(fill="both", expand=True)

        self._views["converter"] = view

    def _show_view(self, view_id):
        """Mostra uma view e esconde as outras."""
        for vid, view_frame in self._views.items():
            if vid == view_id:
                view_frame.pack(fill="both", expand=True)
            else:
                view_frame.pack_forget()

        self._current_view = view_id

        # Atualizar dados nos views que precisam de refresh
        if view_id == "projects":
            self.project_browser.refresh()
        elif view_id == "converter":
            self.converter.refresh_projects()

    def _on_navigate(self, view_id):
        """Handler de navegação da sidebar."""
        self._show_view(view_id)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LÓGICA DE DOWNLOAD
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _on_fetch_playlist(self, url):
        """Busca os vídeos da playlist em thread separada."""
        self.url_input.set_loading(True)
        self.video_list.clear()
        self.progress.reset()
        self._update_status("🔍 Buscando playlist...")

        def _worker():
            result = youtube_service.fetch_playlist(
                url,
                progress_callback=lambda msg: self.after(
                    0, lambda: self._update_status(msg)
                ),
            )
            self.after(0, lambda: self._on_playlist_fetched(url, result))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_playlist_fetched(self, url, result):
        """Callback quando a playlist é listada."""
        self.url_input.set_loading(False)

        if "error" in result:
            self._update_status(f"❌ Erro: {result['error'][:80]}")
            return

        items = result.get("items", [])
        title = result.get("title", "Sem título")

        if not items:
            self._update_status("⚠ Nenhum vídeo encontrado nesta playlist")
            return

        self._playlist_data = {
            "url": url,
            "title": title,
            "items": items,
        }

        self.video_list.set_items(items)
        self._update_status(f"✅ {len(items)} vídeos encontrados — {title}")

    def _on_start_download(self, download_type):
        """Inicia o download dos vídeos selecionados."""
        if not self._playlist_data:
            self._update_status("⚠ Liste uma playlist antes de baixar")
            return

        selected = self.video_list.get_selected_items()
        if not selected:
            self._update_status("⚠ Selecione pelo menos um vídeo")
            return

        # Criar projeto
        project_id = project_manager.create_project(
            self._playlist_data["url"],
            self._playlist_data["title"],
            selected,
        )

        self._current_project_id = project_id
        self.status_bar.set_project(project_id, self._playlist_data["title"])
        project_manager.update_project_status(project_id, "downloading")

        # Desabilitar UI
        self.download_opts.set_downloading(True)
        self.url_input.set_loading(True)
        self.progress.reset()
        self.progress.add_log(f"📁 Projeto #{project_id} criado")
        self.progress.add_log(f"📋 {len(selected)} vídeos para baixar ({download_type})")

        # Iniciar downloads em thread
        threading.Thread(
            target=self._download_worker,
            args=(project_id, selected, download_type),
            daemon=True,
        ).start()

    def _download_worker(self, project_id, items, download_type):
        """Worker thread que executa os downloads sequencialmente."""
        project_path = project_manager.get_project_path(project_id)
        audios_dir = os.path.join(project_path, "originalaudios")
        videos_dir = os.path.join(project_path, "videos")
        total = len(items)
        completed = 0
        has_audio_downloads = False
        expected_downloads = total * (2 if download_type == "both" else 1)
        success_downloads = 0
        failed_downloads = 0

        try:
            for i, item in enumerate(items):
                video_url = item.get("url", "")
                title = item.get("title", f"video_{i}")
                prefix = f"{i:02d}_"

                self.after(0, lambda t=title, idx=i: (
                    self._update_status(f"⬇ [{idx + 1}/{total}] {t[:50]}"),
                    self.progress.add_log(f"\n─── [{idx + 1}/{total}] {t[:60]}"),
                ))

                # Download áudio
                if download_type in ("audio", "both"):
                    def audio_progress(msg, _idx=i):
                        self.after(0, lambda: self.progress.add_log(f"  {msg}"))
                        self.after(0, lambda: self._update_status(msg))

                    audio_path = youtube_service.download_audio(
                        video_url, audios_dir, prefix, audio_progress
                    )
                    if audio_path:
                        has_audio_downloads = True
                        success_downloads += 1
                        rel_path = os.path.relpath(audio_path, project_path)
                        project_manager.update_project_item(project_id, i, {
                            "audio_downloaded": True,
                            "audio_original_file": rel_path,
                        })
                    else:
                        failed_downloads += 1
                        self.after(0, lambda t=title: self.progress.add_log(f"  ✗ Falha no áudio: {t[:60]}"))

                # Download vídeo
                if download_type in ("video", "both"):
                    def video_progress(msg, _idx=i):
                        self.after(0, lambda: self.progress.add_log(f"  {msg}"))
                        self.after(0, lambda: self._update_status(msg))

                    video_path = youtube_service.download_video(
                        video_url, videos_dir, prefix, video_progress
                    )
                    if video_path:
                        success_downloads += 1
                        rel_path = os.path.relpath(video_path, project_path)
                        project_manager.update_project_item(project_id, i, {
                            "video_downloaded": True,
                            "video_file": rel_path,
                        })
                    else:
                        failed_downloads += 1
                        self.after(0, lambda t=title: self.progress.add_log(f"  ✗ Falha no vídeo: {t[:60]}"))

                completed += 1
                progress = completed / total
                self.after(0, lambda p=progress: self.progress.set_progress(p))
        except Exception as e:
            failed_downloads += 1
            self.after(0, lambda: self.progress.add_log(f"✗ Erro inesperado no download: {str(e)[:120]}"))

        # Finalizar
        final_status = "completed" if failed_downloads == 0 else "error"
        project_manager.update_project_status(project_id, final_status)

        def _finish():
            self.download_opts.set_downloading(False)
            self.url_input.set_loading(False)
            self.progress.set_progress(1.0)
            if failed_downloads == 0:
                self.progress.add_log(f"\n✅ Download completo! Projeto #{project_id}")
                self._update_status(f"✅ Download completo — Projeto #{project_id}")
            else:
                self.progress.add_log(
                    f"\n⚠ Concluído com falhas: {success_downloads}/{expected_downloads} arquivos baixados"
                )
                self._update_status(
                    f"⚠ Projeto #{project_id}: {success_downloads}/{expected_downloads} baixados"
                )

            # Se baixou áudios, oferecer conversão
            if has_audio_downloads:
                self.progress.add_log("💡 Vá para 'Conversor MP3' para converter os áudios")
                self._show_conversion_prompt(project_id)

        self.after(0, _finish)

    def _show_conversion_prompt(self, project_id):
        """Mostra diálogo perguntando se o usuário quer converter para MP3."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Converter para MP3?")
        dialog.geometry("420x200")
        dialog.configure(fg_color=COLORS["bg_card"])
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        # Centralizar
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - 210
        y = self.winfo_y() + (self.winfo_height() // 2) - 100
        dialog.geometry(f"+{x}+{y}")

        inner = ctk.CTkFrame(dialog, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=24, pady=20)

        icon = ctk.CTkLabel(
            inner,
            text="🎵",
            font=("Segoe UI Emoji", 36),
        )
        icon.pack(pady=(0, 8))

        msg = ctk.CTkLabel(
            inner,
            text="Deseja converter os áudios baixados\npara formato MP3?",
            font=FONTS["body"],
            text_color=COLORS["text_primary"],
            justify="center",
        )
        msg.pack(pady=(0, 16))

        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(fill="x")

        def _go_converter():
            dialog.destroy()
            self.sidebar.active_view = "converter"
            self.sidebar._update_active("converter")
            self._show_view("converter")

        def _dismiss():
            dialog.destroy()

        no_btn = ctk.CTkButton(
            btn_frame,
            text="Agora não",
            font=FONTS["body"],
            fg_color=COLORS["bg_hover"],
            hover_color=COLORS["border"],
            text_color=COLORS["text_secondary"],
            corner_radius=8,
            height=38,
            command=_dismiss,
        )
        no_btn.pack(side="left", fill="x", expand=True, padx=(0, 6))

        yes_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 Ir para Conversor",
            font=FONTS["body_bold"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_dark"],
            text_color="white",
            corner_radius=8,
            height=38,
            command=_go_converter,
        )
        yes_btn.pack(side="right", fill="x", expand=True, padx=(6, 0))

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # UTILIDADES
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _update_status(self, text):
        """Atualiza a barra de status."""
        self.status_bar.set_status(text)

    def _set_download_bottom_compact(self, compact):
        compact = bool(compact)
        if compact == self._download_bottom_compact:
            return

        self._download_bottom_compact = compact
        self.download_opts.pack_forget()
        self.progress.pack_forget()

        if compact:
            self.download_opts.pack(fill="x", pady=(0, 12))
            self.progress.pack(fill="both", expand=True)
        else:
            self.download_opts.pack(side="left", fill="both", expand=True, padx=(0, 8))
            self.progress.pack(side="right", fill="both", expand=True, padx=(8, 0))

    def _on_window_resize(self, _event=None):
        """Aplica regras de layout responsivo conforme largura da janela."""
        width = self.winfo_width()
        if width <= 1:
            return

        compact_sidebar = width < 1080
        compact_download = width < 1140
        compact_inputs = width < 940
        compact_status = width < 900
        compact_padding = width < 1000

        self.sidebar.set_compact(compact_sidebar)
        self.status_bar.set_compact(compact_status)
        self.url_input.set_compact(compact_inputs)
        self._set_download_bottom_compact(compact_download)

        padx = 12 if compact_padding else 24
        for container in (self.download_padded, self.projects_padded, self.converter_padded):
            container.pack_configure(padx=padx, pady=20)
