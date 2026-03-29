"""
video_list.py — Tabela scrollable de vídeos com checkboxes para seleção.
Componente modular para a view de novo download.
"""

import customtkinter as ctk
from modulos.core.constants import COLORS, FONTS


class VideoList(ctk.CTkFrame):
    """Lista de vídeos da playlist com checkboxes e controles de seleção."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.items = []          # Lista de dicts dos vídeos
        self.checkboxes = []     # Lista de CTkCheckBox
        self.check_vars = []     # Lista de ctk.BooleanVar
        self._build()

    def _build(self):
        """Monta o layout do componente."""

        # ─── Header com controles de seleção ──────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 8))

        title = ctk.CTkLabel(
            header,
            text="🎬  Vídeos da Playlist",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        title.pack(side="left")

        # Contador
        self.count_label = ctk.CTkLabel(
            header,
            text="",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        )
        self.count_label.pack(side="right", padx=(8, 0))

        # Botões de seleção
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")

        self.btn_all = ctk.CTkButton(
            btn_frame,
            text="Todos",
            font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_secondary"],
            corner_radius=6,
            height=28,
            width=65,
            border_width=1,
            border_color=COLORS["border"],
            command=self._select_all,
        )
        self.btn_all.pack(side="left", padx=2)

        self.btn_none = ctk.CTkButton(
            btn_frame,
            text="Nenhum",
            font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_secondary"],
            corner_radius=6,
            height=28,
            width=75,
            border_width=1,
            border_color=COLORS["border"],
            command=self._select_none,
        )
        self.btn_none.pack(side="left", padx=2)

        self.btn_range = ctk.CTkButton(
            btn_frame,
            text="Range",
            font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_secondary"],
            corner_radius=6,
            height=28,
            width=65,
            border_width=1,
            border_color=COLORS["border"],
            command=self._show_range_dialog,
        )
        self.btn_range.pack(side="left", padx=2)

        # ─── Container da lista ──────────────────
        self.list_container = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        self.list_container.pack(fill="both", expand=True)

        # Scrollable frame
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.list_container,
            fg_color="transparent",
            scrollbar_button_color=COLORS["scrollbar"],
            scrollbar_button_hover_color=COLORS["accent"],
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=4, pady=4)

        # Placeholder quando vazio
        self.placeholder = ctk.CTkLabel(
            self.scroll_frame,
            text="📋  Cole uma URL de playlist acima e clique em\n\"Listar Vídeos\" para ver os resultados aqui",
            font=FONTS["body"],
            text_color=COLORS["text_muted"],
            justify="center",
        )
        self.placeholder.pack(expand=True, pady=60)

    def set_items(self, items):
        """Popula a lista com os vídeos da playlist."""
        self.items = items
        self.checkboxes.clear()
        self.check_vars.clear()

        # Limpar conteúdo anterior
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not items:
            self.placeholder = ctk.CTkLabel(
                self.scroll_frame,
                text="📋  Nenhum vídeo encontrado nesta playlist",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
                justify="center",
            )
            self.placeholder.pack(expand=True, pady=60)
            self.count_label.configure(text="")
            return

        self.count_label.configure(text=f"{len(items)} vídeos")

        # Criar rows
        for i, item in enumerate(items):
            self._create_row(i, item)

        # Selecionar todos por padrão
        self._select_all()

    def _create_row(self, index, item):
        """Cria uma linha da lista de vídeos."""
        is_even = index % 2 == 0
        bg = COLORS["bg_card"] if is_even else COLORS["bg_primary"]

        row = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=bg,
            corner_radius=6,
            height=40,
        )
        row.pack(fill="x", padx=4, pady=1)
        row.pack_propagate(False)

        inner = ctk.CTkFrame(row, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=10)

        # Checkbox
        var = ctk.BooleanVar(value=False)
        cb = ctk.CTkCheckBox(
            inner,
            text="",
            variable=var,
            width=24,
            height=24,
            checkbox_width=20,
            checkbox_height=20,
            corner_radius=4,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            border_color=COLORS["border_light"],
            checkmark_color="white",
        )
        cb.pack(side="left", padx=(0, 8), pady=6)

        self.checkboxes.append(cb)
        self.check_vars.append(var)

        # Índice
        idx_label = ctk.CTkLabel(
            inner,
            text=f"{index + 1:02d}.",
            font=FONTS["mono_small"],
            text_color=COLORS["text_muted"],
            width=36,
        )
        idx_label.pack(side="left", padx=(0, 8))

        # Título
        title_label = ctk.CTkLabel(
            inner,
            text=item.get("title", "Sem título"),
            font=FONTS["body"],
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        title_label.pack(side="left", fill="x", expand=True, padx=(0, 12))

        # Duração
        dur_label = ctk.CTkLabel(
            inner,
            text=item.get("duration", "—"),
            font=FONTS["mono_small"],
            text_color=COLORS["text_secondary"],
            width=50,
        )
        dur_label.pack(side="right")

        # Bind hover na row inteira
        for w in [row, inner, idx_label, title_label, dur_label]:
            w.bind("<Enter>", lambda e, r=row: r.configure(
                fg_color=COLORS["bg_hover"]
            ))
            w.bind("<Leave>", lambda e, r=row, b=bg: r.configure(fg_color=b))

    def _select_all(self):
        """Seleciona todos os vídeos."""
        for var in self.check_vars:
            var.set(True)
        self._update_count()

    def _select_none(self):
        """Deseleciona todos os vídeos."""
        for var in self.check_vars:
            var.set(False)
        self._update_count()

    def _show_range_dialog(self):
        """Mostra dialog para seleção por range."""
        if not self.items:
            return

        dialog = ctk.CTkInputDialog(
            text=f"Digite o range (ex: 1-5, 3, 7-10).\nTotal: {len(self.items)} vídeos",
            title="Selecionar por Range",
        )
        result = dialog.get_input()

        if result:
            self._select_none()
            self._apply_range(result)

    def _apply_range(self, range_str):
        """Aplica a seleção por range. Ex: '1-5, 8, 10-12'"""
        try:
            parts = range_str.split(",")
            for part in parts:
                part = part.strip()
                if "-" in part:
                    start, end = part.split("-", 1)
                    start = int(start.strip()) - 1  # 1-indexed → 0-indexed
                    end = int(end.strip())  # inclusive
                    for i in range(start, min(end, len(self.check_vars))):
                        self.check_vars[i].set(True)
                else:
                    idx = int(part.strip()) - 1
                    if 0 <= idx < len(self.check_vars):
                        self.check_vars[idx].set(True)
        except (ValueError, IndexError):
            pass

        self._update_count()

    def _update_count(self):
        """Atualiza o contador de seleção."""
        selected = sum(1 for v in self.check_vars if v.get())
        total = len(self.check_vars)
        self.count_label.configure(text=f"{selected}/{total} selecionados")

    def get_selected_items(self):
        """Retorna lista dos itens selecionados."""
        selected = []
        for i, var in enumerate(self.check_vars):
            if var.get() and i < len(self.items):
                selected.append(self.items[i])
        return selected

    def get_selected_count(self):
        """Retorna número de itens selecionados."""
        return sum(1 for v in self.check_vars if v.get())

    def clear(self):
        """Limpa a lista de vídeos."""
        self.set_items([])
