"""
status_bar.py — Barra de status inferior da aplicação.
Componente modular que mostra informações do estado atual.
"""

import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS
from modulos.services import converter_service


class StatusBar(ctk.CTkFrame):
    """Barra de status na parte inferior da janela."""

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            height=36,
            corner_radius=0,
            fg_color=COLORS["bg_sidebar"],
            **kwargs
        )
        self.pack_propagate(False)
        self._compact = False
        self._build()

    def _build(self):
        """Monta o layout da status bar."""

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16)

        # ─── Status principal (esquerda) ──────────
        self.status_label = ctk.CTkLabel(
            inner,
            text="✅ Pronto",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            anchor="w",
        )
        self.status_label.pack(side="left")

        # ─── Info direita ─────────────────────────
        self.right_frame = ctk.CTkFrame(inner, fg_color="transparent")
        self.right_frame.pack(side="right")

        # FFmpeg status
        ffmpeg_ok = converter_service.check_ffmpeg()
        ff_text = "FFmpeg ✅" if ffmpeg_ok else "FFmpeg ❌"
        ff_color = COLORS["success"] if ffmpeg_ok else COLORS["error"]

        self.ff_label = ctk.CTkLabel(
            self.right_frame,
            text=ff_text,
            font=FONTS["small"],
            text_color=ff_color,
        )
        self.ff_label.pack(side="right", padx=(12, 0))

        # Separador visual
        self.sep = ctk.CTkLabel(
            self.right_frame,
            text="│",
            font=FONTS["small"],
            text_color=COLORS["border"],
        )
        self.sep.pack(side="right", padx=4)

        # Projeto ativo
        self.project_label = ctk.CTkLabel(
            self.right_frame,
            text="Nenhum projeto ativo",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        )
        self.project_label.pack(side="right")

    def set_status(self, text):
        """Define o texto de status principal."""
        self.status_label.configure(text=text)

    def set_project(self, project_id, title=""):
        """Define o projeto ativo na barra."""
        if project_id:
            display = f"Projeto #{project_id}"
            if title:
                display += f" — {title[:30]}"
            self.project_label.configure(
                text=display,
                text_color=COLORS["accent_light"],
            )
        else:
            self.project_label.configure(
                text="Nenhum projeto ativo",
                text_color=COLORS["text_muted"],
            )

    def set_compact(self, compact):
        """Mostra menos informações em telas estreitas."""
        compact = bool(compact)
        if compact == self._compact:
            return

        self._compact = compact
        if compact:
            self.project_label.pack_forget()
            self.sep.pack_forget()
        else:
            self.project_label.pack(side="right")
            self.sep.pack(side="right", padx=4)
