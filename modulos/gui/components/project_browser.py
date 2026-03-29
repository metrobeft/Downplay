"""
project_browser.py — Lista de projetos existentes com opções de gerenciamento.
Componente modular para a view de projetos.
"""

import os
import subprocess
import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS
from modulos.core import project_manager


class ProjectBrowser(ctk.CTkFrame):
    """Navegador de projetos existentes com cards interativos."""

    def __init__(self, parent, on_status_update=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.on_status_update = on_status_update
        self._compact = False
        self._build()

    def _build(self):
        """Monta o layout do browser de projetos."""

        # ─── Header ──────────────────────────────
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", pady=(0, 16))

        self.title = ctk.CTkLabel(
            self.header,
            text="📂  Projetos Existentes",
            font=FONTS["subtitle"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        self.title.pack(side="left")

        self.refresh_btn = ctk.CTkButton(
            self.header,
            text="🔄  Atualizar",
            font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_secondary"],
            corner_radius=8,
            height=32,
            width=110,
            border_width=1,
            border_color=COLORS["border"],
            command=self.refresh,
        )
        self.refresh_btn.pack(side="right")

        self.bind("<Configure>", self._on_resize)

        # ─── Container scrollable ─────────────────
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["scrollbar"],
            scrollbar_button_hover_color=COLORS["accent"],
        )
        self.scroll_frame.pack(fill="both", expand=True)

        # Carregar projetos
        self.refresh()

    def refresh(self):
        """Recarrega a lista de projetos."""
        # Limpar
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        projects = project_manager.list_projects()

        if not projects:
            empty = ctk.CTkLabel(
                self.scroll_frame,
                text="📭  Nenhum projeto encontrado\n\nVá para 'Novo Download' para criar um projeto",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
                justify="center",
            )
            empty.pack(expand=True, pady=80)
            return

        for proj in reversed(projects):  # Mais recente primeiro
            self._create_project_card(proj)

    def _create_project_card(self, proj):
        """Cria um card para um projeto."""
        card = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        card.pack(fill="x", padx=4, pady=6)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        # ─── Linha 1: ID + Título ──────────────
        row1 = ctk.CTkFrame(inner, fg_color="transparent")
        row1.pack(fill="x")

        # Badge do ID
        id_badge = ctk.CTkFrame(
            row1,
            fg_color=COLORS["accent"],
            corner_radius=6,
            width=40,
            height=28,
        )
        id_badge.pack(side="left", padx=(0, 12))
        id_badge.pack_propagate(False)

        id_label = ctk.CTkLabel(
            id_badge,
            text=f"#{proj['id']}",
            font=FONTS["small_bold"],
            text_color="white",
        )
        id_label.pack(expand=True)

        title = ctk.CTkLabel(
            row1,
            text=proj.get("playlist_title", "Sem título"),
            font=FONTS["body_bold"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        title.pack(side="left", fill="x", expand=True)

        # Status badge
        status = proj.get("status", "created")
        status_colors = {
            "created": COLORS["warning"],
            "downloading": COLORS["accent"],
            "completed": COLORS["success"],
            "error": COLORS["error"],
        }
        status_labels = {
            "created": "Criado",
            "downloading": "Baixando",
            "completed": "Completo",
            "error": "Erro",
        }

        status_badge = ctk.CTkLabel(
            row1,
            text=f"  {status_labels.get(status, status)}  ",
            font=FONTS["small_bold"],
            text_color="white",
            fg_color=status_colors.get(status, COLORS["text_muted"]),
            corner_radius=6,
        )
        status_badge.pack(side="right")

        # ─── Linha 2: Metadata ─────────────────
        row2 = ctk.CTkFrame(inner, fg_color="transparent")
        row2.pack(fill="x", pady=(8, 0))

        meta_text = f"📹 {proj.get('total_videos', '?')} vídeos  •  📅 {proj.get('created_at', '?')[:10]}"
        meta = ctk.CTkLabel(
            row2,
            text=meta_text,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        meta.pack(side="left")

        # ─── Botões de ação ────────────────────
        actions = ctk.CTkFrame(row2, fg_color="transparent")
        actions.pack(side="right")

        open_btn = ctk.CTkButton(
            actions,
            text="📁 Abrir",
            font=FONTS["small_bold"],
            fg_color="transparent",
            hover_color=COLORS["bg_hover"],
            text_color=COLORS["accent_light"],
            corner_radius=6,
            height=28,
            width=80,
            command=lambda p=proj: self._open_folder(p),
        )
        open_btn.pack(side="left", padx=2)

        del_btn = ctk.CTkButton(
            actions,
            text="🗑 Deletar",
            font=FONTS["small_bold"],
            fg_color="transparent",
            hover_color=COLORS["error"],
            text_color=COLORS["error"],
            corner_radius=6,
            height=28,
            width=90,
            command=lambda p=proj: self._delete_project(p),
        )
        del_btn.pack(side="left", padx=2)

        def _adapt_row2(_event=None):
            compact = row2.winfo_width() < 560
            meta.pack_forget()
            actions.pack_forget()
            if compact:
                meta.pack(fill="x", pady=(0, 6))
                actions.pack(fill="x")
            else:
                meta.pack(side="left")
                actions.pack(side="right")

        row2.bind("<Configure>", _adapt_row2)

        # Hover no card
        for w in [card, inner, row1, row2, title, meta]:
            w.bind("<Enter>", lambda e, c=card: c.configure(border_color=COLORS["accent"]))
            w.bind("<Leave>", lambda e, c=card: c.configure(border_color=COLORS["border"]))

    def _open_folder(self, proj):
        """Abre a pasta do projeto no explorador de arquivos."""
        path = project_manager.get_project_path(proj["id"])
        if os.path.exists(path):
            subprocess.Popen(f'explorer "{path}"')
            if self.on_status_update:
                self.on_status_update(f"📁 Pasta do projeto #{proj['id']} aberta")

    def _delete_project(self, proj):
        """Deleta um projeto após confirmação."""
        dialog = ctk.CTkInputDialog(
            text=f"Digite '{proj['id']}' para confirmar a exclusão do projeto:",
            title="Confirmar Exclusão",
        )
        result = dialog.get_input()

        if result and result.strip() == proj["id"]:
            project_manager.delete_project(proj["id"])
            self.refresh()
            if self.on_status_update:
                self.on_status_update(f"🗑 Projeto #{proj['id']} removido")

    def _on_resize(self, _event=None):
        compact = self.winfo_width() < 640
        if compact == self._compact:
            return

        self._compact = compact
        self.title.pack_forget()
        self.refresh_btn.pack_forget()

        if compact:
            self.title.pack(fill="x", pady=(0, 8))
            self.refresh_btn.pack(fill="x")
        else:
            self.title.pack(side="left")
            self.refresh_btn.pack(side="right")
