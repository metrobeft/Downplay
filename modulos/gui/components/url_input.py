"""
url_input.py — Campo de entrada de URL da playlist com botão de listar.
Componente modular para a view de novo download.
"""

import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS


class UrlInput(ctk.CTkFrame):
    """Campo de URL com botão de listagem de playlist."""

    def __init__(self, parent, on_fetch=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.on_fetch = on_fetch
        self._is_loading = False
        self._compact = False
        self._build()

    def _build(self):
        """Monta o layout do input de URL."""

        # ─── Título da seção ──────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))

        title = ctk.CTkLabel(
            header,
            text="📋  URL da Playlist",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        title.pack(side="left")

        # ─── Container do input ───────────────────
        input_container = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        input_container.pack(fill="x")

        self.inner = ctk.CTkFrame(input_container, fg_color="transparent")
        self.inner.pack(fill="x", padx=16, pady=14)

        # Campo de texto
        self.url_entry = ctk.CTkEntry(
            self.inner,
            placeholder_text="Cole a URL da playlist do YouTube aqui...",
            font=FONTS["body"],
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            corner_radius=8,
            height=42,
            border_width=1,
        )
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 12))

        # Bind Enter
        self.url_entry.bind("<Return>", lambda e: self._on_fetch_click())

        # Botão de listar
        self.fetch_btn = ctk.CTkButton(
            self.inner,
            text="🔍  Listar Vídeos",
            font=FONTS["body_bold"],
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            corner_radius=8,
            height=42,
            width=160,
            command=self._on_fetch_click,
        )
        self.fetch_btn.pack(side="right")

        # ─── Dica ────────────────────────────────
        hint = ctk.CTkLabel(
            self,
            text="💡 Suporta playlists públicas e não-listadas do YouTube",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        hint.pack(fill="x", pady=(8, 0))

    def _on_fetch_click(self):
        """Handler do botão de listar."""
        if self._is_loading:
            return

        url = self.url_entry.get().strip()
        if url and self.on_fetch:
            self.on_fetch(url)

    def set_loading(self, loading):
        """Altera o estado de carregamento do botão."""
        self._is_loading = loading
        if loading:
            self.fetch_btn.configure(
                text="⏳  Carregando...",
                state="disabled",
                fg_color=COLORS["text_muted"],
            )
            self.url_entry.configure(state="disabled")
        else:
            self.fetch_btn.configure(
                text="🔍  Listar Vídeos",
                state="normal",
                fg_color=COLORS["accent"],
            )
            self.url_entry.configure(state="normal")

    def get_url(self):
        """Retorna a URL atual do campo."""
        return self.url_entry.get().strip()

    def clear(self):
        """Limpa o campo de URL."""
        self.url_entry.delete(0, "end")

    def set_compact(self, compact):
        """Ajusta layout do input para telas estreitas."""
        compact = bool(compact)
        if compact == self._compact:
            return

        self._compact = compact
        self.url_entry.pack_forget()
        self.fetch_btn.pack_forget()

        if compact:
            self.url_entry.pack(fill="x", expand=True, pady=(0, 8))
            self.fetch_btn.configure(width=0)
            self.fetch_btn.pack(fill="x")
        else:
            self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 12))
            self.fetch_btn.configure(width=160)
            self.fetch_btn.pack(side="right")
