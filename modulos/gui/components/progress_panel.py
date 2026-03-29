"""
progress_panel.py — Painel de progresso com barra e log de operações.
Componente modular para feedback visual durante downloads.
"""

import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS


class ProgressPanel(ctk.CTkFrame):
    """Painel com barra de progresso e log de mensagens."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self._build()

    def _build(self):
        """Monta o layout do painel de progresso."""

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
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.pack(fill="x", pady=(0, 10))

        title = ctk.CTkLabel(
            header,
            text="📊  Progresso",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        title.pack(side="left")

        self.percent_label = ctk.CTkLabel(
            header,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["accent_light"],
        )
        self.percent_label.pack(side="right")

        # ─── Barra de progresso ───────────────────
        self.progress_bar = ctk.CTkProgressBar(
            inner,
            height=10,
            corner_radius=5,
            fg_color=COLORS["bg_primary"],
            progress_color=COLORS["accent"],
        )
        self.progress_bar.pack(fill="x", pady=(0, 8))
        self.progress_bar.set(0)

        # ─── Status atual ─────────────────────────
        self.status_label = ctk.CTkLabel(
            inner,
            text="Aguardando...",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        self.status_label.pack(fill="x", pady=(0, 8))

        # ─── Separador ───────────────────────────
        sep = ctk.CTkFrame(inner, height=1, fg_color=COLORS["border"])
        sep.pack(fill="x", pady=(2, 8))

        # ─── Log de operações ─────────────────────
        log_header = ctk.CTkLabel(
            inner,
            text="Log",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
            anchor="w",
        )
        log_header.pack(fill="x")

        self.log_text = ctk.CTkTextbox(
            inner,
            font=FONTS["mono_small"],
            fg_color=COLORS["bg_primary"],
            text_color=COLORS["text_secondary"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"],
            wrap="word",
            height=120,
            state="disabled",
        )
        self.log_text.pack(fill="both", expand=True, pady=(4, 0))

    def set_progress(self, value):
        """Define o progresso (0.0 a 1.0)."""
        self.progress_bar.set(value)
        percent = int(value * 100)
        self.percent_label.configure(text=f"{percent}%")

        # Mudar cor baseado no progresso
        if value >= 1.0:
            self.progress_bar.configure(progress_color=COLORS["success"])
            self.percent_label.configure(text_color=COLORS["success"])
        else:
            self.progress_bar.configure(progress_color=COLORS["accent"])
            self.percent_label.configure(text_color=COLORS["accent_light"])

    def set_status(self, text):
        """Define o texto de status atual."""
        self.status_label.configure(text=text)

    def add_log(self, message):
        """Adiciona uma mensagem ao log."""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def clear_log(self):
        """Limpa o log de operações."""
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def reset(self):
        """Reseta o painel para o estado inicial."""
        self.set_progress(0)
        self.percent_label.configure(text="")
        self.set_status("Aguardando...")
        self.clear_log()
