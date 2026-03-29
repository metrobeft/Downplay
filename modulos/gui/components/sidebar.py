"""
sidebar.py — Barra de navegação lateral com botões de view.
Componente modular para trocar entre as views do app.
"""

import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS, SIDEBAR_WIDTH, SIDEBAR_ITEMS


class Sidebar(ctk.CTkFrame):
    """Sidebar de navegação lateral com botões estilizados."""

    def __init__(self, parent, on_navigate=None, **kwargs):
        super().__init__(
            parent,
            width=SIDEBAR_WIDTH,
            corner_radius=0,
            fg_color=COLORS["bg_sidebar"],
            **kwargs
        )
        self.on_navigate = on_navigate
        self.active_view = "download"
        self.buttons = {}
        self._compact = False

        self.pack_propagate(False)
        self._build()

    def _build(self):
        """Monta todos os widgets da sidebar."""

        # ─── Logo / Título ────────────────────────
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="x", padx=16, pady=(24, 8))

        self.title_label = ctk.CTkLabel(
            logo_frame,
            text="⬇ Downplay",
            font=FONTS["title"],
            text_color=COLORS["accent_light"],
            anchor="w",
        )
        self.title_label.pack(fill="x")

        self.subtitle_label = ctk.CTkLabel(
            logo_frame,
            text="YouTube Playlist Downloader",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        self.subtitle_label.pack(fill="x", pady=(0, 4))

        # ─── Separador ───────────────────────────
        sep = ctk.CTkFrame(self, height=1, fg_color=COLORS["border"])
        sep.pack(fill="x", padx=16, pady=(8, 16))

        # ─── Botões de Navegação ──────────────────
        for item in SIDEBAR_ITEMS:
            btn = self._create_nav_button(item)
            self.buttons[item["id"]] = btn

        # ─── Spacer ──────────────────────────────
        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        # ─── Footer ──────────────────────────────
        sep2 = ctk.CTkFrame(self, height=1, fg_color=COLORS["border"])
        sep2.pack(fill="x", padx=16, pady=(0, 8))

        self.version_label = ctk.CTkLabel(
            self,
            text="v1.0.0",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        )
        self.version_label.pack(pady=(0, 16))

        # Marcar view ativa
        self._update_active(self.active_view)

    def _create_nav_button(self, item):
        """Cria um botão de navegação estilizado."""
        btn_frame = ctk.CTkFrame(self, fg_color="transparent", cursor="hand2")
        btn_frame.pack(fill="x", padx=10, pady=3)

        inner = ctk.CTkFrame(
            btn_frame,
            fg_color="transparent",
            corner_radius=10,
            height=44,
        )
        inner.pack(fill="x", padx=0, pady=0)
        inner.pack_propagate(False)

        content = ctk.CTkFrame(inner, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=14)

        icon_label = ctk.CTkLabel(
            content,
            text=item["icon"],
            font=FONTS["icon"],
            text_color=COLORS["text_secondary"],
            width=28,
        )
        icon_label.pack(side="left", pady=8)

        text_label = ctk.CTkLabel(
            content,
            text=item["label"],
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            anchor="w",
        )
        text_label.pack(side="left", padx=(8, 0), fill="x", expand=True)

        # Highlight lateral (indicador ativo)
        indicator = ctk.CTkFrame(
            inner,
            width=3,
            corner_radius=2,
            fg_color="transparent",
        )
        indicator.place(x=0, rely=0.15, relheight=0.7)

        # Guardar referências
        btn_data = {
            "frame": inner,
            "icon": icon_label,
            "text": text_label,
            "indicator": indicator,
            "content": content,
            "id": item["id"],
        }

        # Bind click em todos os widgets filhos
        for widget in [inner, content, icon_label, text_label, btn_frame]:
            widget.bind("<Button-1>", lambda e, d=btn_data: self._on_click(d))
            widget.configure(cursor="hand2")

        # Hover effects
        for widget in [inner, content, icon_label, text_label, btn_frame]:
            widget.bind("<Enter>", lambda e, d=btn_data: self._on_hover(d, True))
            widget.bind("<Leave>", lambda e, d=btn_data: self._on_hover(d, False))

        return btn_data

    def _on_click(self, btn_data):
        """Handler de clique no botão."""
        view_id = btn_data["id"]
        if view_id != self.active_view:
            self.active_view = view_id
            self._update_active(view_id)
            if self.on_navigate:
                self.on_navigate(view_id)

    def _on_hover(self, btn_data, entering):
        """Efeito hover nos botões."""
        if btn_data["id"] == self.active_view:
            return  # Não alterar o botão ativo

        if entering:
            btn_data["frame"].configure(fg_color=COLORS["bg_hover"])
        else:
            btn_data["frame"].configure(fg_color="transparent")

    def _update_active(self, active_id):
        """Atualiza o visual do botão ativo."""
        for vid, btn_data in self.buttons.items():
            if vid == active_id:
                btn_data["frame"].configure(fg_color=COLORS["bg_card"])
                btn_data["icon"].configure(text_color=COLORS["accent_light"])
                btn_data["text"].configure(
                    text_color=COLORS["text_primary"],
                    font=FONTS["body_bold"],
                )
                btn_data["indicator"].configure(fg_color=COLORS["accent"])
            else:
                btn_data["frame"].configure(fg_color="transparent")
                btn_data["icon"].configure(text_color=COLORS["text_secondary"])
                btn_data["text"].configure(
                    text_color=COLORS["text_secondary"],
                    font=FONTS["body"],
                )
                btn_data["indicator"].configure(fg_color="transparent")

    def set_compact(self, compact):
        """
        Alterna entre modo normal e compacto para telas estreitas.
        No modo compacto, mantém apenas os ícones para liberar espaço.
        """
        compact = bool(compact)
        if compact == self._compact:
            return

        self._compact = compact
        self.configure(width=74 if compact else SIDEBAR_WIDTH)

        if compact:
            self.title_label.configure(text="⬇", anchor="center")
            self.subtitle_label.pack_forget()
            self.version_label.pack_forget()
            self.version_label.pack(pady=(0, 12))
        else:
            self.title_label.configure(text="⬇ Downplay", anchor="w")
            self.subtitle_label.pack(fill="x", pady=(0, 4))
            self.version_label.pack_forget()
            self.version_label.pack(pady=(0, 16))

        for btn_data in self.buttons.values():
            if compact:
                btn_data["text"].pack_forget()
                btn_data["icon"].configure(width=24)
                btn_data["icon"].pack_forget()
                btn_data["icon"].pack(side="left", pady=8, expand=True)
            else:
                btn_data["icon"].pack_forget()
                btn_data["icon"].configure(width=28)
                btn_data["icon"].pack(side="left", pady=8)
                btn_data["text"].pack(side="left", padx=(8, 0), fill="x", expand=True)
