"""
download_options.py — Painel de opções de download (áudio/vídeo/ambos) com botão de download.
Componente modular para a view de novo download.
"""

import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS


class DownloadOptions(ctk.CTkFrame):
    """Painel com radio buttons de tipo de download e botão de ação."""

    def __init__(self, parent, on_download=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.on_download = on_download
        self._is_downloading = False
        self.download_type = ctk.StringVar(value="audio")
        self._build()

    def _build(self):
        """Monta o layout das opções de download."""

        # ─── Card container ──────────────────────
        card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        card.pack(fill="both", expand=True)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=16)

        # ─── Título ──────────────────────────────
        title = ctk.CTkLabel(
            inner,
            text="⚙️  Tipo de Download",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        title.pack(fill="x", pady=(0, 14))

        # ─── Radio buttons ───────────────────────
        options = [
            ("audio",      "🎵  Apenas Áudio",        "Baixa o áudio original (webm/m4a)"),
            ("video",      "🎬  Apenas Vídeo",        "Baixa vídeo completo (mp4)"),
            ("both",       "🎵🎬  Áudio + Vídeo",     "Baixa ambos separadamente"),
        ]

        for value, label, description in options:
            opt_frame = ctk.CTkFrame(inner, fg_color="transparent")
            opt_frame.pack(fill="x", pady=3)

            rb = ctk.CTkRadioButton(
                opt_frame,
                text=label,
                variable=self.download_type,
                value=value,
                font=FONTS["body"],
                text_color=COLORS["text_primary"],
                fg_color=COLORS["accent"],
                hover_color=COLORS["accent_hover"],
                border_color=COLORS["border_light"],
                radiobutton_width=20,
                radiobutton_height=20,
            )
            rb.pack(anchor="w")

            desc = ctk.CTkLabel(
                opt_frame,
                text=description,
                font=FONTS["small"],
                text_color=COLORS["text_muted"],
                anchor="w",
            )
            desc.pack(anchor="w", padx=(32, 0), pady=(0, 2))

        # ─── Separador ───────────────────────────
        sep = ctk.CTkFrame(inner, height=1, fg_color=COLORS["border"])
        sep.pack(fill="x", pady=(16, 14))

        # ─── Botão de download ────────────────────
        self.download_btn = ctk.CTkButton(
            inner,
            text="⬇  BAIXAR SELECIONADOS",
            font=FONTS["body_bold"],
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            corner_radius=10,
            height=46,
            command=self._on_download_click,
        )
        self.download_btn.pack(fill="x")

    def _on_download_click(self):
        """Handler do botão de download."""
        if self._is_downloading:
            return
        if self.on_download:
            self.on_download(self.download_type.get())

    def set_downloading(self, downloading):
        """Altera o estado de carregamento."""
        self._is_downloading = downloading
        if downloading:
            self.download_btn.configure(
                text="⏳  Baixando...",
                state="disabled",
                fg_color=COLORS["warning"],
            )
        else:
            self.download_btn.configure(
                text="⬇  BAIXAR SELECIONADOS",
                state="normal",
                fg_color=COLORS["accent"],
            )

    def get_type(self):
        """Retorna o tipo de download selecionado."""
        return self.download_type.get()
