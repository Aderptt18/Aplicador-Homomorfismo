"""
interfaz.py  –  v2.0
---------------------
Rediseño completo de la interfaz del Aplicador de Homomorfismos.

Características:
  • Tema claro moderno (paleta índigo / esmeralda / grises suaves)
  • Tres paneles responsivos con grid configurado correctamente
  • Panel izquierdo compacto con tabla de reglas editable (inline edit/delete)
  • Panel central con contador de caracteres y resultados con color
  • Panel derecho con tarjetas de historial y búsqueda en tiempo real
  • Hover effects en todos los botones
  • Barra de estado inferior
  • Atajos de teclado: Ctrl+Enter = Aplicar, Ctrl+L = Limpiar, Ctrl+S = Guardar

Autor:  Proyecto Académico – Autómatas y Lenguajes Formales
Versión: 2.0
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from homomorfismo import Homomorfismo
from utils import (
    formatear_resultado_completo,
    exportar_a_txt,
    crear_entrada_historial,
    validar_simbolo,
    validar_cadena_entrada,
)

# ─────────────────────────────────────────────────────────────────────────────
# PALETA DE COLORES
# ─────────────────────────────────────────────────────────────────────────────
BG_MAIN      = "#F5F7FA"   # fondo general
BG_PANEL     = "#FFFFFF"   # paneles / tarjetas
BG_INPUT     = "#F9FAFB"   # campos de texto
BG_RESULT    = "#F8FAFC"   # área de resultado

PRIMARY      = "#4F46E5"   # índigo – acción principal
PRIMARY_HOV  = "#6366F1"   # índigo hover
SECONDARY    = "#10B981"   # esmeralda – agregar / éxito
SEC_HOV      = "#059669"   # esmeralda hover
DANGER       = "#EF4444"   # rojo – errores / eliminar
DANGER_HOV   = "#DC2626"
NEUTRAL      = "#6B7280"   # gris – limpiar / neutro
NEUTRAL_HOV  = "#4B5563"
INFO_CLR     = "#3B82F6"   # azul – copiar / exportar
INFO_HOV     = "#2563EB"

FG_MAIN      = "#1F2937"   # texto principal
FG_DIM       = "#6B7280"   # texto secundario
FG_LIGHT     = "#9CA3AF"   # texto terciario / placeholder
FG_WHITE     = "#FFFFFF"

BORDER       = "#E5E7EB"   # borde normal
BORDER_FOCUS = "#4F46E5"   # borde al enfocar

SUCCESS_TXT  = "#16A34A"   # resultado correcto
ERROR_TXT    = "#DC2626"   # resultado erróneo
STEP_SIM     = "#4F46E5"   # símbolo en pasos
STEP_IMG     = "#374151"   # imagen en pasos
CARD_HIST    = "#EEF2FF"   # fondo tarjeta historial

FONT         = "Segoe UI"
MONO         = "Consolas"

# Mapa hover para botones
_HOVER_MAP = {
    PRIMARY:   PRIMARY_HOV,
    SECONDARY: SEC_HOV,
    DANGER:    DANGER_HOV,
    NEUTRAL:   NEUTRAL_HOV,
    INFO_CLR:  INFO_HOV,
}


# ─────────────────────────────────────────────────────────────────────────────
# ESTILOS ttk
# ─────────────────────────────────────────────────────────────────────────────
def _aplicar_estilos() -> None:
    s = ttk.Style()
    s.theme_use("clam")
    s.configure("TScrollbar",
                background=BG_PANEL, troughcolor=BG_MAIN,
                relief="flat", borderwidth=0, width=7)
    s.map("TScrollbar", background=[("active", BORDER)])


# ─────────────────────────────────────────────────────────────────────────────
# CLASE PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────
class AplicadorApp(tk.Tk):
    """Ventana principal – Aplicador de Homomorfismos v2."""

    MAX_CHARS = 1000  # límite de caracteres en la cadena de entrada

    def __init__(self):
        super().__init__()
        self.title("Aplicador de Homomorfismos")
        self.geometry("1200x720")
        self.minsize(920, 580)
        self.configure(bg=BG_MAIN)

        _aplicar_estilos()

        # ── Modelos de datos ────────────────────────────────────────────
        self.homo          = Homomorfismo()
        self.reglas_data:  list[dict] = []  # {'sim': str, 'img': str}
        self.historial:    list[dict] = []
        self.hist_filtrado:list[dict] = []
        self._editando_idx: int | None = None  # índice de regla en edición

        # ── Construir interfaz ──────────────────────────────────────────
        self._ui_titulo()
        self._ui_cuerpo()
        self._ui_estado()
        self._registrar_atajos()

    # =====================================================================
    # ESTRUCTURA GLOBAL
    # =====================================================================

    def _ui_titulo(self):
        """Barra de título superior."""
        bar = tk.Frame(self, bg=PRIMARY, height=48)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        tk.Label(bar, text="∑", font=(FONT, 20, "bold"),
                 bg=PRIMARY, fg=FG_WHITE).pack(side="left", padx=(14, 4))
        tk.Label(bar, text="Aplicador de Homomorfismos",
                 font=(FONT, 14, "bold"), bg=PRIMARY, fg=FG_WHITE
                 ).pack(side="left")
        tk.Label(bar, text="Autómatas y Lenguajes Formales",
                 font=(FONT, 9), bg=PRIMARY, fg="#A5B4FC"
                 ).pack(side="right", padx=14)

    def _ui_cuerpo(self):
        """Contenedor principal de tres columnas."""
        cuerpo = tk.Frame(self, bg=BG_MAIN)
        cuerpo.pack(fill="both", expand=True, padx=10, pady=(8, 0))

        # Pesos de columnas: izquierda=27%, central=46%, derecha=27%
        cuerpo.columnconfigure(0, weight=27, minsize=230)
        cuerpo.columnconfigure(1, weight=46, minsize=340)
        cuerpo.columnconfigure(2, weight=27, minsize=230)
        cuerpo.rowconfigure(0, weight=1)

        self._panel_izquierdo(cuerpo)
        self._panel_central(cuerpo)
        self._panel_derecho(cuerpo)

    def _ui_estado(self):
        """Barra de estado inferior."""
        sep = tk.Frame(self, bg=BORDER, height=1)
        sep.pack(fill="x")

        bar = tk.Frame(self, bg=BG_PANEL)
        bar.pack(fill="x", side="bottom")

        self.lbl_status_reglas = tk.Label(
            bar, text="0 reglas cargadas",
            font=(FONT, 8), bg=BG_PANEL, fg=FG_DIM)
        self.lbl_status_reglas.pack(side="left", padx=12, pady=4)

        self.lbl_status_app = tk.Label(
            bar, text="● Listo para aplicar homomorfismo",
            font=(FONT, 8), bg=BG_PANEL, fg=SECONDARY)
        self.lbl_status_app.pack(side="right", padx=12, pady=4)

    def _registrar_atajos(self):
        self.bind("<Control-Return>", lambda _: self._aplicar())
        self.bind("<Control-l>",      lambda _: self._limpiar())
        self.bind("<Control-s>",      lambda _: self._guardar_reglas())

    # =====================================================================
    # PANEL IZQUIERDO – Definir Homomorfismo h(x)
    # =====================================================================

    def _panel_izquierdo(self, padre):
        card = self._make_card(padre, col=0)
        card.rowconfigure(3, weight=1)  # tabla crece

        # Encabezado del panel
        self._make_card_header(card, "⊕  Definir Homomorfismo h(x)", row=0)

        # ── Fila de ingreso de nueva regla ──────────────────────────────
        fila_add = tk.Frame(card, bg=BG_PANEL)
        fila_add.grid(row=1, column=0, sticky="ew", padx=10, pady=(10, 4))
        fila_add.columnconfigure(1, weight=1)

        tk.Label(fila_add, text="Símbolo", font=(FONT, 8),
                 bg=BG_PANEL, fg=FG_DIM).grid(row=0, column=0)
        tk.Label(fila_add, text="h(x) (reemplazo)", font=(FONT, 8),
                 bg=BG_PANEL, fg=FG_DIM).grid(row=0, column=1, sticky="w", padx=(6, 0))

        self.ent_sim = self._make_entry(fila_add, "Ej: a", width=6)
        self.ent_sim.grid(row=1, column=0, padx=(0, 5))

        self.ent_img = self._make_entry(fila_add, "Ej: 01")
        self.ent_img.grid(row=1, column=1, sticky="ew", padx=(0, 5))

        self.btn_add = self._make_button(fila_add, "+ Agregar",
                                         self._agregar_regla,
                                         SECONDARY, font_size=9)
        self.btn_add.grid(row=1, column=2)

        self.ent_sim.bind("<Return>", lambda _: self._agregar_regla())
        self.ent_img.bind("<Return>", lambda _: self._agregar_regla())

        # ── Cabecera de la tabla ────────────────────────────────────────
        sep = tk.Frame(card, bg=BORDER, height=1)
        sep.grid(row=2, column=0, sticky="ew", padx=10, pady=(4, 0))

        cab = tk.Frame(card, bg="#F3F4F6")
        cab.grid(row=2, column=0, sticky="ew", padx=10, pady=(1, 0))
        tk.Label(cab, text="Símbolo", font=(FONT, 8, "bold"),
                 bg="#F3F4F6", fg=FG_DIM, width=9, anchor="w"
                 ).pack(side="left", padx=6, pady=3)
        tk.Label(cab, text="h(x)", font=(FONT, 8, "bold"),
                 bg="#F3F4F6", fg=FG_DIM, anchor="w"
                 ).pack(side="left")

        # ── Tabla scrollable ────────────────────────────────────────────
        wrap = tk.Frame(card, bg=BG_PANEL)
        wrap.grid(row=3, column=0, sticky="nsew", padx=10, pady=4)
        wrap.columnconfigure(0, weight=1)
        wrap.rowconfigure(0, weight=1)

        self.cv_tabla = tk.Canvas(wrap, bg=BG_PANEL,
                                  highlightthickness=0)
        sb_t = ttk.Scrollbar(wrap, orient="vertical",
                             command=self.cv_tabla.yview)
        self.cv_tabla.configure(yscrollcommand=sb_t.set)

        self.fr_tabla = tk.Frame(self.cv_tabla, bg=BG_PANEL)
        self._wid_tabla = self.cv_tabla.create_window(
            (0, 0), window=self.fr_tabla, anchor="nw")

        self.fr_tabla.bind("<Configure>",
                           lambda _: self.cv_tabla.configure(
                               scrollregion=self.cv_tabla.bbox("all")))
        self.cv_tabla.bind("<Configure>",
                           lambda e: self.cv_tabla.itemconfig(
                               self._wid_tabla, width=e.width))

        self.cv_tabla.grid(row=0, column=0, sticky="nsew")
        sb_t.grid(row=0, column=1, sticky="ns")

        self._render_tabla()

        # ── Botón guardar ───────────────────────────────────────────────
        self._make_button(card, "💾  Guardar reglas",
                          self._guardar_reglas, PRIMARY
                          ).grid(row=4, column=0, sticky="ew",
                                 padx=10, pady=(4, 10), ipady=4)

    # ── Renderizado de la tabla de reglas ─────────────────────────────────

    def _render_tabla(self):
        """Redibuja todas las filas de la tabla de reglas."""
        for w in self.fr_tabla.winfo_children():
            w.destroy()

        if not self.reglas_data:
            tk.Label(self.fr_tabla,
                     text="No hay reglas. Agrega una arriba.",
                     font=(FONT, 9), bg=BG_PANEL, fg=FG_LIGHT,
                     pady=18).pack()
            self.fr_tabla.update_idletasks()
            self.cv_tabla.configure(
                scrollregion=self.cv_tabla.bbox("all"))
            return

        for i, r in enumerate(self.reglas_data):
            bg = BG_PANEL if i % 2 == 0 else BG_INPUT
            fila = tk.Frame(self.fr_tabla, bg=bg)
            fila.pack(fill="x")
            fila.columnconfigure(1, weight=1)

            sym = r["sim"] or "ε"
            img = r["img"] if r["img"] else "ε"

            tk.Label(fila, text=sym, font=(MONO, 10, "bold"),
                     bg=bg, fg=PRIMARY, width=5,
                     anchor="center").pack(side="left", padx=(6, 0), pady=3)
            tk.Label(fila, text="›", font=(FONT, 10),
                     bg=bg, fg=FG_DIM).pack(side="left", padx=3)
            tk.Label(fila, text=img, font=(MONO, 10),
                     bg=bg, fg=FG_MAIN, anchor="w"
                     ).pack(side="left", fill="x", expand=True)

            # Botón editar
            lbl_e = tk.Label(fila, text="✏", font=(FONT, 10),
                             bg=bg, fg=INFO_CLR, cursor="hand2")
            lbl_e.pack(side="right", padx=(0, 3))
            lbl_e.bind("<Button-1>", lambda _, idx=i: self._editar_regla(idx))

            # Botón eliminar
            lbl_d = tk.Label(fila, text="🗑", font=(FONT, 10),
                             bg=bg, fg=DANGER, cursor="hand2")
            lbl_d.pack(side="right", padx=(0, 4))
            lbl_d.bind("<Button-1>", lambda _, idx=i: self._eliminar_regla(idx))

        self.fr_tabla.update_idletasks()
        self.cv_tabla.configure(scrollregion=self.cv_tabla.bbox("all"))

    # ── Acciones de reglas ────────────────────────────────────────────────

    def _agregar_regla(self):
        sim = self.ent_sim.get().strip()
        img = self.ent_img.get()

        # Ignorar si son los placeholders
        if sim in ("Ej: a", ""):
            self._set_status("⚠ Ingresa un símbolo válido.", error=True)
            return
        if img == "Ej: 01":
            img = ""

        err = validar_simbolo(sim)
        if err:
            self._set_status(f"⚠ {err}", error=True)
            return

        # Duplicados
        if any(r["sim"] == sim for r in self.reglas_data):
            self._set_status(f"⚠ El símbolo '{sim}' ya tiene regla.", error=True)
            return

        self.reglas_data.append({"sim": sim, "img": img})
        self._limpiar_entradas_regla()
        self._render_tabla()
        self._actualizar_reglas_status()

    def _editar_regla(self, idx: int):
        """Carga la regla en los inputs para edición."""
        r = self.reglas_data[idx]
        # Limpiar entradas y poner valores
        self.ent_sim.delete(0, "end")
        self.ent_sim.insert(0, r["sim"])
        self.ent_sim.config(fg=FG_MAIN)

        self.ent_img.delete(0, "end")
        self.ent_img.insert(0, r["img"])
        self.ent_img.config(fg=FG_MAIN)

        self._editando_idx = idx
        self.btn_add.config(text="↺ Actualizar",
                            command=self._actualizar_regla,
                            bg=INFO_CLR)
        self.ent_sim.focus()

    def _actualizar_regla(self):
        if self._editando_idx is None:
            return
        sim = self.ent_sim.get().strip()
        img = self.ent_img.get()
        if img == "Ej: 01":
            img = ""

        err = validar_simbolo(sim)
        if err:
            self._set_status(f"⚠ {err}", error=True)
            return

        self.reglas_data[self._editando_idx] = {"sim": sim, "img": img}
        self._editando_idx = None
        self.btn_add.config(text="+ Agregar",
                            command=self._agregar_regla,
                            bg=SECONDARY)
        self._limpiar_entradas_regla()
        self._render_tabla()
        self._actualizar_reglas_status()

    def _eliminar_regla(self, idx: int):
        r = self.reglas_data[idx]
        img_txt = r["img"] if r["img"] else "ε"
        if messagebox.askyesno("Eliminar regla",
                               f"¿Eliminar  h({r['sim']}) = {img_txt} ?",
                               parent=self):
            self.reglas_data.pop(idx)
            self._render_tabla()
            self._actualizar_reglas_status()

    def _guardar_reglas(self):
        if not self.reglas_data:
            messagebox.showwarning("Sin reglas",
                                   "Agrega al menos una regla antes de guardar.",
                                   parent=self)
            return
        self.homo.limpiar_reglas()
        for r in self.reglas_data:
            self.homo.agregar_regla(r["sim"], r["img"])
        n = len(self.homo.reglas)
        self._actualizar_reglas_status()
        self._set_status(f"✓ {n} regla(s) guardadas en el homomorfismo.", error=False)
        messagebox.showinfo("Guardado",
                            f"Se guardaron {n} regla(s) correctamente.",
                            parent=self)

    def _limpiar_entradas_regla(self):
        self.ent_sim.delete(0, "end")
        self.ent_sim.insert(0, "Ej: a")
        self.ent_sim.config(fg=FG_LIGHT)
        self.ent_img.delete(0, "end")
        self.ent_img.insert(0, "Ej: 01")
        self.ent_img.config(fg=FG_LIGHT)

    def _actualizar_reglas_status(self):
        n = len(self.reglas_data)
        self.lbl_status_reglas.config(
            text=f"{n} regla{'s' if n != 1 else ''} cargada{'s' if n != 1 else ''}")

    # =====================================================================
    # PANEL CENTRAL – Cadena de Entrada + Resultado
    # =====================================================================

    def _panel_central(self, padre):
        outer = tk.Frame(padre, bg=BG_MAIN)
        outer.grid(row=0, column=1, sticky="nsew", padx=6, pady=8)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)  # resultado crece

        # ── Tarjeta superior: cadena de entrada ─────────────────────────
        card_top = tk.Frame(outer, bg=BG_PANEL,
                            highlightthickness=1,
                            highlightbackground=BORDER)
        card_top.grid(row=0, column=0, sticky="ew")
        card_top.columnconfigure(0, weight=1)

        tk.Label(card_top, text="  ↵  Cadena de entrada",
                 font=(FONT, 9, "bold"),
                 bg="#F3F4F6", fg=FG_DIM, anchor="w", pady=6
                 ).grid(row=0, column=0, sticky="ew")

        # Entry con borde dinámico
        border_ent = tk.Frame(card_top, bg=BORDER, bd=1)
        border_ent.grid(row=1, column=0, sticky="ew", padx=12, pady=(8, 0))
        border_ent.columnconfigure(0, weight=1)

        self.ent_cadena = tk.Entry(
            border_ent,
            font=(FONT, 13),
            bg=BG_INPUT, fg=FG_MAIN,
            insertbackground=PRIMARY,
            relief="flat", bd=8)
        self.ent_cadena.grid(row=0, column=0, sticky="ew")
        self.ent_cadena.bind("<Return>",    lambda _: self._aplicar())
        self.ent_cadena.bind("<KeyRelease>", self._on_cadena_key)
        self.ent_cadena.bind("<FocusIn>",
                             lambda _: border_ent.config(bg=BORDER_FOCUS))
        self.ent_cadena.bind("<FocusOut>",
                             lambda _: border_ent.config(bg=BORDER))

        # Placeholder manual
        self._add_placeholder(self.ent_cadena,
                              "Escribe la cadena y presiona Enter o el botón...")

        self.lbl_chars = tk.Label(
            border_ent, text="0 / 1000",
            font=(FONT, 8), bg=BG_INPUT, fg=FG_LIGHT, padx=6)
        self.lbl_chars.grid(row=0, column=1)

        # Botones de acción
        btn_row = tk.Frame(card_top, bg=BG_PANEL)
        btn_row.grid(row=2, column=0, sticky="ew", padx=12, pady=(8, 12))
        btn_row.columnconfigure(0, weight=1)

        self._make_button(btn_row, "▶  Aplicar Homomorfismo",
                          self._aplicar, PRIMARY, font_size=11
                          ).grid(row=0, column=0, sticky="ew",
                                 padx=(0, 6), ipady=5)
        self._make_button(btn_row, "✕  Limpiar",
                          self._limpiar, NEUTRAL, font_size=10
                          ).grid(row=0, column=1, ipady=5)

        # ── Tarjeta inferior: resultado ─────────────────────────────────
        card_res = tk.Frame(outer, bg=BG_PANEL,
                            highlightthickness=1,
                            highlightbackground=BORDER)
        card_res.grid(row=1, column=0, sticky="nsew", pady=(6, 0))
        card_res.columnconfigure(0, weight=1)
        card_res.rowconfigure(1, weight=1)

        # Cabecera del resultado con botones acción
        hdr = tk.Frame(card_res, bg="#F3F4F6")
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(0, weight=1)

        tk.Label(hdr, text="  ◈  Resultado",
                 font=(FONT, 9, "bold"),
                 bg="#F3F4F6", fg=FG_DIM, anchor="w", pady=6
                 ).grid(row=0, column=0, sticky="w")

        self._make_button(hdr, "📋 Copiar",
                          self._copiar, INFO_CLR, font_size=8
                          ).grid(row=0, column=1, padx=(0, 4), pady=3)
        self._make_button(hdr, "💾 Exportar TXT",
                          self._exportar, NEUTRAL, font_size=8
                          ).grid(row=0, column=2, padx=(0, 8), pady=3)

        # Área de texto resultado
        res_wrap = tk.Frame(card_res, bg=BORDER, bd=1)
        res_wrap.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        res_wrap.columnconfigure(0, weight=1)
        res_wrap.rowconfigure(0, weight=1)

        self.txt_res = tk.Text(
            res_wrap,
            font=(MONO, 11),
            bg=BG_RESULT, fg=FG_MAIN,
            insertbackground=PRIMARY,
            relief="flat", bd=8,
            state="disabled",
            wrap="word",
            selectbackground="#C7D2FE",
            spacing1=1, spacing2=2, spacing3=3)
        sb_r = ttk.Scrollbar(res_wrap, command=self.txt_res.yview)
        self.txt_res.configure(yscrollcommand=sb_r.set)
        sb_r.pack(side="right", fill="y")
        self.txt_res.pack(fill="both", expand=True)

        # Configuración de tags de color
        self.txt_res.tag_configure("label",
            font=(FONT, 9, "bold"), foreground=FG_DIM)
        self.txt_res.tag_configure("valor",
            font=(MONO, 11), foreground=FG_MAIN)
        self.txt_res.tag_configure("paso_sym",
            font=(MONO, 11, "bold"), foreground=STEP_SIM)
        self.txt_res.tag_configure("paso_arr",
            font=(FONT, 10), foreground=FG_DIM)
        self.txt_res.tag_configure("paso_img",
            font=(MONO, 11), foreground=STEP_IMG)
        self.txt_res.tag_configure("final",
            font=(MONO, 13, "bold"), foreground=SUCCESS_TXT)
        self.txt_res.tag_configure("error",
            font=(FONT, 10), foreground=ERROR_TXT)
        self.txt_res.tag_configure("sep",
            foreground="#D1D5DB", font=(MONO, 7))
        self.txt_res.tag_configure("hist_lbl",
            font=(FONT, 8, "italic"), foreground=FG_LIGHT)

    # =====================================================================
    # PANEL DERECHO – Historial
    # =====================================================================

    def _panel_derecho(self, padre):
        card = self._make_card(padre, col=2)
        card.rowconfigure(2, weight=1)  # lista de tarjetas crece

        self._make_card_header(card, "🕐  Historial de transformaciones", row=0)

        # ── Buscador ────────────────────────────────────────────────────
        bdr_bus = tk.Frame(card, bg=BORDER, bd=1)
        bdr_bus.grid(row=1, column=0, sticky="ew", padx=10, pady=(8, 4))

        tk.Label(bdr_bus, text="🔍", font=(FONT, 10),
                 bg=BG_INPUT, fg=FG_DIM).pack(side="left", padx=(6, 0))

        self.ent_buscar = tk.Entry(
            bdr_bus, font=(FONT, 10),
            bg=BG_INPUT, fg=FG_MAIN,
            insertbackground=PRIMARY, relief="flat", bd=4)
        self.ent_buscar.pack(fill="x", expand=True)
        self.ent_buscar.bind("<KeyRelease>", self._filtrar_historial)
        self._add_placeholder(self.ent_buscar, "Buscar en el historial...")

        # ── Canvas de tarjetas ──────────────────────────────────────────
        wrap_h = tk.Frame(card, bg=BG_PANEL)
        wrap_h.grid(row=2, column=0, sticky="nsew", padx=10, pady=4)
        wrap_h.columnconfigure(0, weight=1)
        wrap_h.rowconfigure(0, weight=1)

        self.cv_hist = tk.Canvas(wrap_h, bg=BG_PANEL,
                                 highlightthickness=0)
        sb_h = ttk.Scrollbar(wrap_h, orient="vertical",
                             command=self.cv_hist.yview)
        self.cv_hist.configure(yscrollcommand=sb_h.set)

        self.fr_hist = tk.Frame(self.cv_hist, bg=BG_PANEL)
        self._wid_hist = self.cv_hist.create_window(
            (0, 0), window=self.fr_hist, anchor="nw")

        self.fr_hist.bind("<Configure>",
                          lambda _: self.cv_hist.configure(
                              scrollregion=self.cv_hist.bbox("all")))
        self.cv_hist.bind("<Configure>",
                          lambda e: self.cv_hist.itemconfig(
                              self._wid_hist, width=e.width))

        self.cv_hist.grid(row=0, column=0, sticky="nsew")
        sb_h.grid(row=0, column=1, sticky="ns")

        self._render_historial()

        # ── Botón borrar historial ──────────────────────────────────────
        self._make_button(card, "🗑  Borrar todo el historial",
                          self._borrar_historial, DANGER, font_size=9
                          ).grid(row=3, column=0, sticky="ew",
                                 padx=10, pady=(4, 10), ipady=4)

    # ── Renderizado del historial ─────────────────────────────────────────

    def _render_historial(self):
        """Redibuja todas las tarjetas del historial."""
        for w in self.fr_hist.winfo_children():
            w.destroy()

        # Decidir qué lista mostrar
        q = self.ent_buscar.get().strip()
        es_placeholder = (self.ent_buscar.cget("fg") == FG_LIGHT)
        lista = (self.hist_filtrado
                 if q and not es_placeholder
                 else self.historial)

        if not lista:
            tk.Label(self.fr_hist,
                     text="Sin entradas en el historial.",
                     font=(FONT, 9), bg=BG_PANEL,
                     fg=FG_LIGHT, pady=24).pack()
        else:
            # Mostrar del más reciente al más antiguo
            for entrada in reversed(lista):
                self._tarjeta_hist(entrada)

        self.fr_hist.update_idletasks()
        self.cv_hist.configure(scrollregion=self.cv_hist.bbox("all"))

    def _tarjeta_hist(self, entrada: dict):
        """Crea una tarjeta visual para una entrada del historial."""
        card = tk.Frame(self.fr_hist, bg=CARD_HIST, cursor="hand2")
        card.pack(fill="x", pady=(0, 5), padx=2)

        # Barra de color lateral (éxito / error)
        barra_color = SECONDARY if entrada["exito"] else DANGER
        tk.Frame(card, bg=barra_color, width=3).pack(side="left", fill="y")

        body = tk.Frame(card, bg=CARD_HIST)
        body.pack(fill="both", expand=True, padx=8, pady=6)

        # Fila superior: cadena + timestamp
        top = tk.Frame(body, bg=CARD_HIST)
        top.pack(fill="x")
        tk.Label(top, text=entrada["cadena"],
                 font=(MONO, 10, "bold"),
                 bg=CARD_HIST, fg=FG_MAIN).pack(side="left")
        tk.Label(top, text=entrada["timestamp"],
                 font=(FONT, 7), bg=CARD_HIST, fg=FG_LIGHT
                 ).pack(side="right")

        # Reglas resumidas
        reg_str = ", ".join(
            f"{s}→{v or 'ε'}"
            for s, v in sorted(entrada["reglas"].items()))
        tk.Label(body, text=reg_str, font=(FONT, 8),
                 bg=CARD_HIST, fg=FG_DIM, anchor="w",
                 wraplength=200, justify="left").pack(fill="x", pady=(2, 0))

        # Resultado
        res_txt   = entrada["resultado"] if entrada["exito"] else "⚠ Error"
        res_color = SECONDARY if entrada["exito"] else DANGER
        tk.Label(body, text=res_txt,
                 font=(MONO, 9, "bold"),
                 bg=CARD_HIST, fg=res_color, anchor="w"
                 ).pack(fill="x", pady=(2, 0))

        # Click → cargar en resultado
        for w in (card, body, top):
            w.bind("<Button-1>",
                   lambda _, e=entrada: self._mostrar_en_resultado(e))

        # Hover effect
        def _set_bg(widgets, color):
            for w in widgets:
                try:
                    w.config(bg=color)
                except tk.TclError:
                    pass

        todos = [card, body, top] + list(body.winfo_children()) + list(top.winfo_children())
        card.bind("<Enter>", lambda _, ws=todos: _set_bg(ws, "#DDE3FF"))
        card.bind("<Leave>", lambda _, ws=todos: _set_bg(ws, CARD_HIST))

    # =====================================================================
    # ACCIONES PRINCIPALES
    # =====================================================================

    def _aplicar(self):
        """Aplica el homomorfismo a la cadena ingresada."""
        cadena = self.ent_cadena.get()

        # Ignorar placeholder
        if self.ent_cadena.cget("fg") == FG_LIGHT or not cadena.strip():
            self._escribir_error("La cadena de entrada no puede estar vacía.")
            return

        if not self.homo.reglas:
            self._escribir_error(
                "No hay reglas guardadas.\n"
                "Define las reglas en el panel izquierdo\n"
                "y presiona  💾 Guardar reglas.")
            return

        try:
            resultado = self.homo.aplicar(cadena)
        except ValueError as exc:
            self._escribir_error(str(exc))
            return

        self._escribir_resultado(cadena, resultado)

        # Guardar en historial
        entrada = crear_entrada_historial(cadena, self.homo.reglas, resultado)
        self.historial.append(entrada)
        self.hist_filtrado = list(self.historial)
        self._render_historial()

        msg = ("✓ Homomorfismo aplicado correctamente."
               if resultado["exito"]
               else "⚠ Transformación con símbolos inválidos.")
        self._set_status(msg, error=not resultado["exito"])

    def _limpiar(self):
        """Limpia la entrada y el área de resultado."""
        self.ent_cadena.delete(0, "end")
        self._add_placeholder(
            self.ent_cadena,
            "Escribe la cadena y presiona Enter o el botón...")
        self.lbl_chars.config(text="0 / 1000", fg=FG_LIGHT)
        self._vaciar_resultado()
        self._set_status("● Listo para aplicar homomorfismo.", error=False)

    def _copiar(self):
        """Copia el resultado al portapapeles."""
        contenido = self.txt_res.get("1.0", "end").strip()
        if not contenido:
            return
        self.clipboard_clear()
        self.clipboard_append(contenido)
        self._set_status("📋 Resultado copiado al portapapeles.", error=False)

    def _exportar(self):
        """Exporta el resultado a un archivo TXT."""
        contenido = self.txt_res.get("1.0", "end").strip()
        if not contenido:
            messagebox.showwarning("Vacío",
                                   "No hay resultado para exportar.",
                                   parent=self)
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texto plano", "*.txt"), ("Todos", "*.*")],
            title="Exportar resultado",
            initialfile="homomorfismo_resultado.txt",
            parent=self)
        if not ruta:
            return
        try:
            msg = exportar_a_txt(contenido, ruta)
            messagebox.showinfo("Exportado", msg, parent=self)
        except OSError as exc:
            messagebox.showerror("Error al exportar", str(exc), parent=self)

    def _mostrar_en_resultado(self, entrada: dict):
        """Reconstruye y muestra el resultado de una entrada histórica."""
        homo_tmp = Homomorfismo()
        for s, v in entrada["reglas"].items():
            homo_tmp.agregar_regla(s, v)
        try:
            resultado = homo_tmp.aplicar(entrada["cadena"])
        except ValueError:
            return
        self._escribir_resultado(
            entrada["cadena"], resultado,
            prefijo=f"[Historial – {entrada['timestamp']}]\n\n")

    def _filtrar_historial(self, _=None):
        q = self.ent_buscar.get().strip().lower()
        es_ph = (self.ent_buscar.cget("fg") == FG_LIGHT)
        if not q or es_ph:
            self.hist_filtrado = list(self.historial)
        else:
            self.hist_filtrado = [
                e for e in self.historial
                if q in e["cadena"].lower()
                or q in e["resultado"].lower()
                or any(q in s.lower() or q in v.lower()
                       for s, v in e["reglas"].items())
            ]
        self._render_historial()

    def _borrar_historial(self):
        if not self.historial:
            return
        if messagebox.askyesno("Confirmar",
                               "¿Borrar todo el historial de transformaciones?",
                               parent=self):
            self.historial.clear()
            self.hist_filtrado.clear()
            self._render_historial()

    # =====================================================================
    # ESCRITURA DE RESULTADOS (COLOREADA)
    # =====================================================================

    def _escribir_resultado(self, cadena: str, resultado: dict,
                            prefijo: str = ""):
        """Escribe el resultado con etiquetas de color diferenciadas."""
        t = self.txt_res
        t.config(state="normal")
        t.delete("1.0", "end")

        def i(txt, *tags):
            t.insert("end", txt, tags)

        sep = "─" * 40 + "\n"

        if prefijo:
            i(prefijo, "hist_lbl")

        i(sep, "sep")
        i("Cadena original  : ", "label")
        i(f"{cadena}\n", "valor")
        i("Alfabeto fuente  : ", "label")
        i(f"{', '.join(sorted(self.homo.reglas.keys()))}\n\n", "valor")
        i("Reglas del homomorfismo:\n", "label")

        for s, v in sorted(self.homo.reglas.items()):
            i(f"  h({s})  =  ", "label")
            i(f"{v or 'ε'}\n", "valor")

        i("\n")

        if resultado["exito"]:
            i("Proceso paso a paso:\n", "label")
            for sym, img in resultado["pasos"]:
                i(f"  {sym}", "paso_sym")
                i("  →  ", "paso_arr")
                i(f"{img or 'ε'}\n", "paso_img")
            i(sep, "sep")
            i("Resultado final  : ", "label")
            i(f"{resultado['resultado']}\n", "final")
        else:
            i("\n")
            i(f"⚠  {resultado['mensaje']}\n", "error")

        i(sep, "sep")
        t.config(state="disabled")

    def _escribir_error(self, msg: str):
        t = self.txt_res
        t.config(state="normal")
        t.delete("1.0", "end")
        t.insert("end", f"⚠  {msg}", "error")
        t.config(state="disabled")
        self._set_status(f"⚠ {msg.splitlines()[0]}", error=True)

    def _vaciar_resultado(self):
        self.txt_res.config(state="normal")
        self.txt_res.delete("1.0", "end")
        self.txt_res.config(state="disabled")

    # =====================================================================
    # HELPERS DE UI
    # =====================================================================

    def _on_cadena_key(self, _=None):
        """Actualiza el contador de caracteres."""
        # No contar si sigue siendo el placeholder
        if self.ent_cadena.cget("fg") == FG_LIGHT:
            return
        n = len(self.ent_cadena.get())
        color = DANGER if n > self.MAX_CHARS else FG_LIGHT
        self.lbl_chars.config(text=f"{n} / {self.MAX_CHARS}", fg=color)

    def _set_status(self, texto: str, error: bool = False):
        """Actualiza la barra de estado inferior."""
        self.lbl_status_app.config(
            text=texto,
            fg=DANGER if error else SECONDARY)

    # ── Componentes reutilizables ─────────────────────────────────────────

    @staticmethod
    def _make_card(parent: tk.Widget, col: int = 0) -> tk.Frame:
        """Tarjeta blanca con borde sutil ubicada en el grid del padre."""
        f = tk.Frame(parent, bg=BG_PANEL,
                     highlightthickness=1,
                     highlightbackground=BORDER)
        f.grid(row=0, column=col, sticky="nsew", padx=3 if col != 0 else 0,
               pady=8)
        f.columnconfigure(0, weight=1)
        return f

    @staticmethod
    def _make_card_header(parent: tk.Widget, texto: str, row: int):
        """Franja de encabezado de color primario dentro de una tarjeta."""
        tk.Label(parent, text=texto,
                 font=(FONT, 10, "bold"),
                 bg=PRIMARY, fg=FG_WHITE,
                 anchor="w", padx=10, pady=7
                 ).grid(row=row, column=0, sticky="ew")

    @staticmethod
    def _make_entry(parent: tk.Widget, placeholder: str = "",
                    width: int = 0) -> tk.Entry:
        """Entry con placeholder integrado y estilo plano."""
        kw: dict = dict(font=(FONT, 10), bg=BG_INPUT, fg=FG_MAIN,
                        insertbackground=PRIMARY, relief="flat", bd=4)
        if width:
            kw["width"] = width
        e = tk.Entry(parent, **kw)
        if placeholder:
            e.insert(0, placeholder)
            e.config(fg=FG_LIGHT)
            e.bind("<FocusIn>",
                   lambda _, en=e, ph=placeholder: (
                       en.delete(0, "end") or en.config(fg=FG_MAIN))
                   if en.get() == ph else None)
            e.bind("<FocusOut>",
                   lambda _, en=e, ph=placeholder: (
                       en.insert(0, ph) or en.config(fg=FG_LIGHT))
                   if not en.get().strip() else None)
        return e

    @staticmethod
    def _make_button(parent: tk.Widget, texto: str, comando,
                     bg_col: str, fg_col: str = FG_WHITE,
                     font_size: int = 10) -> tk.Button:
        """Botón flat con hover effect."""
        btn = tk.Button(
            parent, text=texto, command=comando,
            font=(FONT, font_size, "bold"),
            bg=bg_col, fg=fg_col,
            activebackground=bg_col, activeforeground=fg_col,
            relief="flat", cursor="hand2", bd=0,
            padx=10, pady=3)
        hov = _HOVER_MAP.get(bg_col, bg_col)
        btn.bind("<Enter>", lambda _: btn.config(bg=hov))
        btn.bind("<Leave>", lambda _: btn.config(bg=bg_col))
        return btn

    @staticmethod
    def _add_placeholder(entry: tk.Entry, texto: str):
        """Agrega comportamiento de placeholder a un Entry existente."""
        if not entry.get():
            entry.insert(0, texto)
            entry.config(fg=FG_LIGHT)

        def on_in(_):
            if entry.get() == texto and entry.cget("fg") == FG_LIGHT:
                entry.delete(0, "end")
                entry.config(fg=FG_MAIN)

        def on_out(_):
            if not entry.get().strip():
                entry.insert(0, texto)
                entry.config(fg=FG_LIGHT)

        entry.bind("<FocusIn>",  on_in,  add="+")
        entry.bind("<FocusOut>", on_out, add="+")
