"""
converter_panel.py — Painel de conversão de áudios para MP3.
Componente modular para a view de conversão.
"""

import os
import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS, MEDIA_DIR
from modulos.core import project_manager, config_manager
from modulos.services import converter_service


class ConverterPanel(ctk.CTkFrame):
    """Painel para conversão de áudios originais para MP3."""

    def __init__(self, parent, on_status_update=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.on_status_update = on_status_update
        self._is_converting = False
        self._compact = False
        self._build()

    def _build(self):
        """Monta o layout do painel de conversão."""

        # ─── Header ──────────────────────────────
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", pady=(0, 12))

        self.title = ctk.CTkLabel(
            self.header,
            text="🔄  Conversor de Áudio para MP3",
            font=FONTS["subtitle"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        self.title.pack(side="left")

        # FFmpeg status
        ffmpeg_ok = converter_service.check_ffmpeg()
        ff_status = "✅ FFmpeg OK" if ffmpeg_ok else "❌ FFmpeg não encontrado"
        ff_color = COLORS["success"] if ffmpeg_ok else COLORS["error"]

        self.ffmpeg_label = ctk.CTkLabel(
            self.header,
            text=ff_status,
            font=FONTS["small_bold"],
            text_color=ff_color,
        )
        self.ffmpeg_label.pack(side="right")

        # ─── Seletor de projeto ───────────────────
        proj_frame = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        proj_frame.pack(fill="x", pady=(0, 12))

        self.proj_inner = ctk.CTkFrame(proj_frame, fg_color="transparent")
        self.proj_inner.pack(fill="x", padx=20, pady=14)

        self.proj_label = ctk.CTkLabel(
            self.proj_inner,
            text="Selecionar Projeto:",
            font=FONTS["body_bold"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        self.proj_label.pack(side="left", padx=(0, 12))

        # Combo de projetos
        projects = project_manager.list_projects()
        proj_options = [f"#{p['id']} — {p.get('playlist_title', '?')}" for p in projects]
        if not proj_options:
            proj_options = ["Nenhum projeto encontrado"]

        self.project_combo = ctk.CTkComboBox(
            self.proj_inner,
            values=proj_options,
            font=FONTS["body"],
            dropdown_font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["bg_hover"],
            dropdown_text_color=COLORS["text_primary"],
            text_color=COLORS["text_primary"],
            corner_radius=8,
            height=36,
            width=350,
            command=self._on_project_selected,
        )
        self.project_combo.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.scan_btn = ctk.CTkButton(
            self.proj_inner,
            text="🔍 Buscar Áudios",
            font=FONTS["small_bold"],
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            corner_radius=8,
            height=36,
            width=130,
            command=self._scan_audios,
        )
        self.scan_btn.pack(side="right")

        # ─── Lista de áudios para converter ───────
        self.audio_container = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        self.audio_container.pack(fill="both", expand=True, pady=(0, 12))

        self.audio_scroll = ctk.CTkScrollableFrame(
            self.audio_container,
            fg_color="transparent",
            scrollbar_button_color=COLORS["scrollbar"],
            scrollbar_button_hover_color=COLORS["accent"],
        )
        self.audio_scroll.pack(fill="both", expand=True, padx=4, pady=4)

        # Placeholder
        self.placeholder = ctk.CTkLabel(
            self.audio_scroll,
            text="🎵  Selecione um projeto e clique em 'Buscar Áudios'\npara encontrar áudios não convertidos",
            font=FONTS["body"],
            text_color=COLORS["text_muted"],
            justify="center",
        )
        self.placeholder.pack(expand=True, pady=60)

        self.audio_checks = []
        self.audio_files = []

        # ─── Barra de ações ──────────────────────
        self.action_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.action_bar.pack(fill="x")

        self.selection_controls = ctk.CTkFrame(self.action_bar, fg_color="transparent")
        self.selection_controls.pack(side="left")

        sel_all_btn = ctk.CTkButton(
            self.selection_controls,
            text="Todos",
            font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_secondary"],
            corner_radius=6,
            height=32,
            width=65,
            border_width=1,
            border_color=COLORS["border"],
            command=self._select_all,
        )
        sel_all_btn.pack(side="left", padx=2)
        self.sel_all_btn = sel_all_btn

        sel_none_btn = ctk.CTkButton(
            self.selection_controls,
            text="Nenhum",
            font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_secondary"],
            corner_radius=6,
            height=32,
            width=75,
            border_width=1,
            border_color=COLORS["border"],
            command=self._select_none,
        )
        sel_none_btn.pack(side="left", padx=2)
        self.sel_none_btn = sel_none_btn

        # Progress
        self.conv_progress = ctk.CTkProgressBar(
            self.action_bar,
            height=8,
            corner_radius=4,
            fg_color=COLORS["bg_primary"],
            progress_color=COLORS["accent"],
        )
        self.conv_progress.pack(side="left", fill="x", expand=True, padx=16)
        self.conv_progress.set(0)

        self.convert_btn = ctk.CTkButton(
            self.action_bar,
            text="🔄  CONVERTER PARA MP3",
            font=FONTS["body_bold"],
            fg_color=COLORS["success"],
            hover_color=COLORS["success_dark"],
            text_color="white",
            corner_radius=10,
            height=40,
            width=220,
            command=self._start_conversion,
        )
        self.convert_btn.pack(side="right")
        self.bind("<Configure>", self._on_resize)

    def _get_selected_project_id(self):
        """Extrai o ID do projeto selecionado no combo."""
        text = self.project_combo.get()
        if text.startswith("#") and "—" in text:
            return text.split("#")[1].split("—")[0].strip()
        return None

    def _on_project_selected(self, value):
        """Handler quando um projeto é selecionado."""
        pass  # Scan manual via botão

    def _scan_audios(self):
        """Busca áudios não convertidos no projeto selecionado."""
        project_id = self._get_selected_project_id()
        if not project_id:
            return

        # Limpar lista anterior
        for widget in self.audio_scroll.winfo_children():
            widget.destroy()
        self.audio_checks.clear()
        self.audio_files.clear()

        project_path = project_manager.get_project_path(project_id)
        audios_dir = os.path.join(project_path, "originalaudios")
        mp3_dir = os.path.join(project_path, "mp3")

        if not os.path.exists(audios_dir):
            self._show_placeholder("📭  Pasta de áudios não encontrada")
            return

        # Listar arquivos de áudio na pasta
        audio_files = []
        for f in os.listdir(audios_dir):
            full_path = os.path.join(audios_dir, f)
            if os.path.isfile(full_path):
                # Verificar se já tem MP3
                basename = os.path.splitext(f)[0]
                mp3_path = os.path.join(mp3_dir, f"{basename}.mp3")
                already_converted = os.path.exists(mp3_path)
                audio_files.append({
                    "name": f,
                    "path": full_path,
                    "converted": already_converted,
                    "mp3_path": mp3_path,
                })

        if not audio_files:
            self._show_placeholder("📭  Nenhum arquivo de áudio encontrado neste projeto")
            return

        # Criar rows
        for i, af in enumerate(audio_files):
            var = ctk.BooleanVar(value=not af["converted"])

            row_bg = COLORS["bg_card"] if i % 2 == 0 else COLORS["bg_primary"]
            row = ctk.CTkFrame(self.audio_scroll, fg_color=row_bg, corner_radius=6, height=38)
            row.pack(fill="x", padx=4, pady=1)
            row.pack_propagate(False)

            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=10)

            cb = ctk.CTkCheckBox(
                inner,
                text="",
                variable=var,
                width=24,
                checkbox_width=18,
                checkbox_height=18,
                corner_radius=4,
                fg_color=COLORS["accent"],
                hover_color=COLORS["accent_hover"],
                border_color=COLORS["border_light"],
                checkmark_color="white",
            )
            cb.pack(side="left", padx=(0, 8), pady=6)

            name_label = ctk.CTkLabel(
                inner,
                text=af["name"],
                font=FONTS["body"],
                text_color=COLORS["text_primary"],
                anchor="w",
            )
            name_label.pack(side="left", fill="x", expand=True)

            status = "✅ MP3" if af["converted"] else "⏳ Pendente"
            s_color = COLORS["success"] if af["converted"] else COLORS["warning"]
            status_label = ctk.CTkLabel(
                inner,
                text=status,
                font=FONTS["small_bold"],
                text_color=s_color,
            )
            status_label.pack(side="right")

            self.audio_checks.append(var)
            self.audio_files.append(af)

        if self.on_status_update:
            unconverted = sum(1 for af in audio_files if not af["converted"])
            self.on_status_update(f"🎵 {len(audio_files)} áudios encontrados, {unconverted} pendentes")

    def _show_placeholder(self, text):
        """Mostra mensagem placeholder."""
        for widget in self.audio_scroll.winfo_children():
            widget.destroy()

        label = ctk.CTkLabel(
            self.audio_scroll,
            text=text,
            font=FONTS["body"],
            text_color=COLORS["text_muted"],
            justify="center",
        )
        label.pack(expand=True, pady=60)

    def _select_all(self):
        for var in self.audio_checks:
            var.set(True)

    def _select_none(self):
        for var in self.audio_checks:
            var.set(False)

    def _start_conversion(self):
        """Inicia a conversão dos áudios selecionados."""
        if self._is_converting:
            return

        project_id = self._get_selected_project_id()
        if not project_id:
            return

        # Coletar arquivos selecionados
        selected = []
        for i, var in enumerate(self.audio_checks):
            if var.get() and i < len(self.audio_files):
                af = self.audio_files[i]
                if not af["converted"]:
                    selected.append(af)

        if not selected:
            if self.on_status_update:
                self.on_status_update("⚠ Nenhum áudio pendente selecionado")
            return

        self._is_converting = True
        self.convert_btn.configure(text="⏳ Convertendo...", state="disabled")

        project_path = project_manager.get_project_path(project_id)
        mp3_dir = os.path.join(project_path, "mp3")
        file_list = [af["path"] for af in selected]

        total = len(file_list)
        converted = [0]

        def progress_cb(msg):
            try:
                self.after(0, lambda: self._update_conv_status(msg))
                if "Convertido:" in msg or "✓" in msg:
                    converted[0] += 1
                    progress = converted[0] / total if total > 0 else 0
                    self.after(0, lambda p=progress: self.conv_progress.set(p))
            except Exception:
                pass

        def done_cb(results):
            def _finish():
                self._is_converting = False
                self.convert_btn.configure(
                    text="🔄  CONVERTER PARA MP3",
                    state="normal",
                )
                self.conv_progress.set(1.0)
                self.conv_progress.configure(progress_color=COLORS["success"])

                # Atualizar JSON do projeto
                proj_data = config_manager.load_project(project_id)
                if proj_data:
                    for input_path, output_path, success in results:
                        if success and proj_data.get("items"):
                            basename = os.path.splitext(os.path.basename(input_path))[0]
                            for item in proj_data["items"]:
                                orig = item.get("audio_original_file", "")
                                if orig and basename in orig:
                                    item["mp3_converted"] = True
                                    item["mp3_file"] = f"mp3/{os.path.basename(output_path)}"
                    config_manager.save_project(project_id, proj_data)

                # Refresh lista
                self._scan_audios()

                successes = sum(1 for _, _, s in results if s)
                if self.on_status_update:
                    self.on_status_update(f"✅ Conversão completa: {successes}/{total}")

            self.after(0, _finish)

        converter_service.batch_convert_async(
            file_list, mp3_dir,
            progress_callback=progress_cb,
            done_callback=done_cb,
        )

    def _update_conv_status(self, msg):
        """Atualiza status na UI."""
        if self.on_status_update:
            self.on_status_update(msg)

    def refresh_projects(self):
        """Atualiza a lista de projetos no combo."""
        projects = project_manager.list_projects()
        proj_options = [f"#{p['id']} — {p.get('playlist_title', '?')}" for p in projects]
        if not proj_options:
            proj_options = ["Nenhum projeto encontrado"]
        self.project_combo.configure(values=proj_options)

    def _on_resize(self, _event=None):
        compact = self.winfo_width() < 900
        if compact == self._compact:
            return
        self._compact = compact

        # Header
        self.title.pack_forget()
        self.ffmpeg_label.pack_forget()
        if compact:
            self.title.pack(fill="x", pady=(0, 6))
            self.ffmpeg_label.pack(fill="x")
        else:
            self.title.pack(side="left")
            self.ffmpeg_label.pack(side="right")

        # Seletor de projeto
        self.proj_label.pack_forget()
        self.project_combo.pack_forget()
        self.scan_btn.pack_forget()
        if compact:
            self.proj_label.pack(fill="x", pady=(0, 6))
            self.project_combo.pack(fill="x", pady=(0, 8))
            self.scan_btn.configure(width=0)
            self.scan_btn.pack(fill="x")
        else:
            self.proj_label.pack(side="left", padx=(0, 12))
            self.project_combo.pack(side="left", fill="x", expand=True, padx=(0, 12))
            self.scan_btn.configure(width=130)
            self.scan_btn.pack(side="right")

        # Barra de ações
        self.selection_controls.pack_forget()
        self.conv_progress.pack_forget()
        self.convert_btn.pack_forget()
        if compact:
            self.selection_controls.pack(fill="x", pady=(0, 8))
            self.conv_progress.pack(fill="x", pady=(0, 10))
            self.convert_btn.configure(width=0)
            self.convert_btn.pack(fill="x")
        else:
            self.selection_controls.pack(side="left")
            self.conv_progress.pack(side="left", fill="x", expand=True, padx=16)
            self.convert_btn.configure(width=220)
            self.convert_btn.pack(side="right")
