"""
interfaz.py
-----------
Módulo de interfaz gráfica para el Aplicador de Homomorfismos.
Construido con Tkinter (librería estándar de Python).

Diseño:
  - Panel izquierdo : ingreso de reglas del homomorfismo.
  - Panel central   : ingreso de cadena y área de resultados.
  - Panel derecho   : historial de transformaciones.

Autor:  Proyecto Académico – Autómatas y Lenguajes Formales
Versión: 1.0
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from homomorfismo import Homomorfismo
from utils import (
    formatear_resultado_completo,
    exportar_a_txt,
    crear_entrada_historial,
    formatear_entrada_historial,
    validar_simbolo,
    validar_cadena_entrada,
)

# ── Paleta de colores ──────────────────────────────────────────────────
BG_MAIN    = "#1e1e2e"   # fondo general (azul oscuro)
BG_PANEL   = "#2a2a3e"   # paneles laterales
BG_CARD    = "#313145"   # tarjetas internas
ACCENT     = "#7c6af7"   # violeta principal
ACCENT2    = "#56cfb2"   # verde menta (éxito)
ERROR_CLR  = "#f28b82"   # rojo suave (error)
FG_MAIN    = "#e0e0f0"   # texto principal
FG_DIM     = "#8888aa"   # texto secundario
BTN_FG     = "#ffffff"   # texto de botones
FONT_FAM   = "Segoe UI"


class AplicadorApp(tk.Tk):
    """Ventana principal de la aplicación."""

    def __init__(self):
        super().__init__()
        self.title("Aplicador de Homomorfismos")
        self.geometry("1150x720")
        self.minsize(900, 600)
        self.configure(bg=BG_MAIN)

        # Modelo de datos
        self.homo = Homomorfismo()
        self.historial: list[dict] = []          # lista de entradas de historial
        self.reglas_filas: list[dict] = []       # filas dinámicas de reglas

        self._construir_ui()

    # ==================================================================
    # Construcción de la UI
    # ==================================================================

    def _construir_ui(self):
        """Crea todos los widgets de la ventana principal."""
        self._barra_titulo()
        contenedor = tk.Frame(self, bg=BG_MAIN)
        contenedor.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        contenedor.columnconfigure(0, weight=3)
        contenedor.columnconfigure(1, weight=4)
        contenedor.columnconfigure(2, weight=3)
        contenedor.rowconfigure(0, weight=1)

        self._panel_reglas(contenedor)
        self._panel_central(contenedor)
        self._panel_historial(contenedor)

    # -- Barra de título -----------------------------------------------

    def _barra_titulo(self):
        barra = tk.Frame(self, bg=ACCENT, height=52)
        barra.pack(fill="x")
        barra.pack_propagate(False)

        tk.Label(
            barra,
            text="  ∑  Aplicador de Homomorfismos",
            font=(FONT_FAM, 16, "bold"),
            bg=ACCENT, fg=BTN_FG,
        ).pack(side="left", padx=16, pady=10)

        tk.Label(
            barra,
            text="Autómatas y Lenguajes Formales",
            font=(FONT_FAM, 10),
            bg=ACCENT, fg="#d0d0ff",
        ).pack(side="right", padx=16)

    # -- Panel izquierdo: reglas del homomorfismo ----------------------

    def _panel_reglas(self, padre):
        frame = tk.Frame(padre, bg=BG_PANEL, bd=0)
        frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=6)

        self._seccion_label(frame, "Definir Homomorfismo h(x)")

        # Cabecera de columnas
        cab = tk.Frame(frame, bg=BG_PANEL)
        cab.pack(fill="x", padx=10, pady=(2, 0))
        tk.Label(cab, text="Símbolo", font=(FONT_FAM, 9, "bold"),
                 bg=BG_PANEL, fg=FG_DIM, width=10).pack(side="left")
        tk.Label(cab, text="h(x) =", font=(FONT_FAM, 9, "bold"),
                 bg=BG_PANEL, fg=FG_DIM).pack(side="left", padx=(8, 0))

        # Contenedor con scroll para las filas de reglas
        self.canvas_reglas = tk.Canvas(frame, bg=BG_PANEL,
                                       highlightthickness=0, height=280)
        sb = ttk.Scrollbar(frame, orient="vertical",
                           command=self.canvas_reglas.yview)
        self.frame_reglas_inner = tk.Frame(self.canvas_reglas, bg=BG_PANEL)

        self.canvas_reglas.create_window((0, 0), window=self.frame_reglas_inner,
                                         anchor="nw")
        self.canvas_reglas.configure(yscrollcommand=sb.set)
        self.frame_reglas_inner.bind(
            "<Configure>",
            lambda e: self.canvas_reglas.configure(
                scrollregion=self.canvas_reglas.bbox("all")
            ),
        )
        self.canvas_reglas.pack(side="left", fill="both", expand=True, padx=10)
        sb.pack(side="right", fill="y", pady=(0, 4))

        # Agrega una fila inicial
        self._agregar_fila_regla()

        # Botones de gestión de reglas
        btn_frame = tk.Frame(frame, bg=BG_PANEL)
        btn_frame.pack(fill="x", padx=10, pady=6)

        self._btn(btn_frame, "+ Agregar símbolo", self._agregar_fila_regla,
                  ACCENT).pack(side="left", fill="x", expand=True, padx=(0, 4))
        self._btn(btn_frame, "✕ Quitar último", self._quitar_ultima_fila,
                  "#5a5a7a").pack(side="left", fill="x", expand=True)

        # Vista previa de reglas cargadas
        self._seccion_label(frame, "Reglas cargadas")
        self.lbl_reglas_cargadas = tk.Label(
            frame,
            text="(ninguna)",
            font=(FONT_FAM, 9),
            bg=BG_CARD, fg=ACCENT2,
            justify="left", anchor="nw",
            wraplength=220,
            padx=8, pady=6,
        )
        self.lbl_reglas_cargadas.pack(fill="x", padx=10, pady=(0, 6))

        self._btn(frame, "Guardar reglas", self._guardar_reglas,
                  ACCENT2, fg="#1a1a2e").pack(fill="x", padx=10, pady=(0, 8))

    def _agregar_fila_regla(self):
        """Agrega una fila de entrada (símbolo + imagen) al panel de reglas."""
        fila = tk.Frame(self.frame_reglas_inner, bg=BG_PANEL)
        fila.pack(fill="x", pady=2)

        ent_sim = tk.Entry(fila, width=8, font=(FONT_FAM, 11),
                           bg=BG_CARD, fg=FG_MAIN,
                           insertbackground=FG_MAIN,
                           relief="flat", bd=4)
        ent_sim.pack(side="left")

        tk.Label(fila, text="→", bg=BG_PANEL, fg=FG_DIM,
                 font=(FONT_FAM, 11)).pack(side="left", padx=4)

        ent_img = tk.Entry(fila, width=14, font=(FONT_FAM, 11),
                           bg=BG_CARD, fg=FG_MAIN,
                           insertbackground=FG_MAIN,
                           relief="flat", bd=4)
        ent_img.pack(side="left")

        self.reglas_filas.append({"sim": ent_sim, "img": ent_img, "frame": fila})

    def _quitar_ultima_fila(self):
        if len(self.reglas_filas) <= 1:
            messagebox.showwarning("Aviso", "Debe haber al menos una regla.")
            return
        ultima = self.reglas_filas.pop()
        ultima["frame"].destroy()

    def _guardar_reglas(self):
        """Lee las filas y carga las reglas en el objeto Homomorfismo."""
        self.homo.limpiar_reglas()
        errores = []

        for idx, fila in enumerate(self.reglas_filas, start=1):
            simbolo = fila["sim"].get().strip()
            imagen  = fila["img"].get()          # imagen puede ser vacía (ε)

            if not simbolo and not imagen:
                continue                         # fila completamente vacía → ignorar

            error = validar_simbolo(simbolo)
            if error:
                errores.append(f"Fila {idx}: {error}")
                continue

            self.homo.agregar_regla(simbolo, imagen)

        if errores:
            messagebox.showerror("Errores en las reglas", "\n".join(errores))
            return

        if not self.homo.reglas:
            messagebox.showwarning("Aviso", "No se cargó ninguna regla válida.")
            return

        # Actualizar vista previa
        preview = "\n".join(
            f"h({s}) = {v}" for s, v in sorted(self.homo.reglas.items())
        )
        self.lbl_reglas_cargadas.config(text=preview)
        messagebox.showinfo("Éxito",
                            f"Se cargaron {len(self.homo.reglas)} regla(s).")

    # -- Panel central: cadena + resultados ----------------------------

    def _panel_central(self, padre):
        frame = tk.Frame(padre, bg=BG_PANEL)
        frame.grid(row=0, column=1, sticky="nsew", padx=6, pady=6)

        self._seccion_label(frame, "Cadena de entrada")

        ent_frame = tk.Frame(frame, bg=BG_PANEL)
        ent_frame.pack(fill="x", padx=10, pady=(0, 6))

        self.ent_cadena = tk.Entry(
            ent_frame,
            font=(FONT_FAM, 14),
            bg=BG_CARD, fg=FG_MAIN,
            insertbackground=FG_MAIN,
            relief="flat", bd=6,
        )
        self.ent_cadena.pack(fill="x", ipady=6)
        self.ent_cadena.bind("<Return>", lambda e: self._aplicar())

        tk.Label(frame, text="Escribe la cadena y presiona Enter o el botón.",
                 font=(FONT_FAM, 8), bg=BG_PANEL, fg=FG_DIM).pack(padx=10, anchor="w")

        # Botones de acción principales
        acc = tk.Frame(frame, bg=BG_PANEL)
        acc.pack(fill="x", padx=10, pady=8)

        self._btn(acc, "▶  Aplicar Homomorfismo", self._aplicar,
                  ACCENT, font_size=11).pack(side="left", fill="x",
                                             expand=True, ipady=4, padx=(0, 4))
        self._btn(acc, "🗑 Limpiar", self._limpiar,
                  "#5a5a7a").pack(side="left", ipady=4)

        # Área de resultados
        self._seccion_label(frame, "Resultado")

        res_frame = tk.Frame(frame, bg=BG_CARD, bd=0)
        res_frame.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        self.txt_resultado = tk.Text(
            res_frame,
            font=("Consolas", 11),
            bg=BG_CARD, fg=FG_MAIN,
            insertbackground=FG_MAIN,
            relief="flat",
            padx=10, pady=10,
            state="disabled",
            wrap="word",
            selectbackground=ACCENT,
        )
        sb_res = ttk.Scrollbar(res_frame, command=self.txt_resultado.yview)
        self.txt_resultado.configure(yscrollcommand=sb_res.set)
        sb_res.pack(side="right", fill="y")
        self.txt_resultado.pack(fill="both", expand=True)

        # Configurar etiquetas de color para el texto
        self.txt_resultado.tag_configure("exito",  foreground=ACCENT2)
        self.txt_resultado.tag_configure("error",  foreground=ERROR_CLR)
        self.txt_resultado.tag_configure("acento", foreground=ACCENT)
        self.txt_resultado.tag_configure("dim",    foreground=FG_DIM)

        # Botón de exportar
        self._btn(frame, "💾  Exportar a TXT", self._exportar,
                  "#4a9eff").pack(fill="x", padx=10, pady=(0, 10))

    # -- Panel derecho: historial --------------------------------------

    def _panel_historial(self, padre):
        frame = tk.Frame(padre, bg=BG_PANEL)
        frame.grid(row=0, column=2, sticky="nsew", padx=(6, 0), pady=6)

        self._seccion_label(frame, "Historial de transformaciones")

        list_frame = tk.Frame(frame, bg=BG_CARD)
        list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        sb_h = ttk.Scrollbar(list_frame)
        sb_h.pack(side="right", fill="y")

        self.listbox_hist = tk.Listbox(
            list_frame,
            font=("Consolas", 8),
            bg=BG_CARD, fg=FG_MAIN,
            selectbackground=ACCENT,
            relief="flat",
            activestyle="none",
            yscrollcommand=sb_h.set,
        )
        self.listbox_hist.pack(fill="both", expand=True)
        sb_h.config(command=self.listbox_hist.yview)
        self.listbox_hist.bind("<<ListboxSelect>>", self._ver_historial)

        # Contador
        self.lbl_contador = tk.Label(
            frame,
            text="0 transformaciones",
            font=(FONT_FAM, 8),
            bg=BG_PANEL, fg=FG_DIM,
        )
        self.lbl_contador.pack(padx=10, anchor="w")

        self._btn(frame, "🗑 Borrar historial", self._borrar_historial,
                  "#5a5a7a").pack(fill="x", padx=10, pady=(4, 10))

    # ==================================================================
    # Acciones principales
    # ==================================================================

    def _aplicar(self):
        """Lee la cadena, aplica el homomorfismo y muestra el resultado."""
        cadena = self.ent_cadena.get()

        # Validaciones previas
        err_cadena = validar_cadena_entrada(cadena)
        if err_cadena:
            self._mostrar_error(err_cadena)
            return

        if not self.homo.reglas:
            self._mostrar_error(
                "No hay reglas cargadas.\n"
                "Define las reglas y presiona 'Guardar reglas'."
            )
            return

        # Aplicar el homomorfismo (puede lanzar ValueError)
        try:
            resultado = self.homo.aplicar(cadena)
        except ValueError as exc:
            self._mostrar_error(str(exc))
            return

        # Formatear y mostrar
        texto = formatear_resultado_completo(cadena, self.homo.reglas, resultado)
        self._escribir_resultado(texto, "exito" if resultado["exito"] else "error")

        # Agregar al historial
        entrada = crear_entrada_historial(cadena, self.homo.reglas, resultado)
        self.historial.append(entrada)
        self.listbox_hist.insert("end", formatear_entrada_historial(entrada))
        self.listbox_hist.yview_moveto(1)          # scroll al final
        self.lbl_contador.config(
            text=f"{len(self.historial)} transformación(es)"
        )

    def _limpiar(self):
        """Limpia la cadena de entrada y el área de resultados."""
        self.ent_cadena.delete(0, "end")
        self._escribir_resultado("", None)

    def _exportar(self):
        """Exporta el contenido del área de resultados a un archivo TXT."""
        contenido = self.txt_resultado.get("1.0", "end").strip()
        if not contenido:
            messagebox.showwarning("Aviso", "No hay resultados para exportar.")
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivo de texto", "*.txt"), ("Todos", "*.*")],
            title="Guardar resultados",
            initialfile="homomorfismo_resultado.txt",
        )
        if not ruta:
            return

        try:
            msg = exportar_a_txt(contenido, ruta)
            messagebox.showinfo("Exportado", msg)
        except OSError as exc:
            messagebox.showerror("Error al exportar", str(exc))

    def _ver_historial(self, _event=None):
        """Al seleccionar una entrada del historial, reconstruye y muestra su resultado."""
        sel = self.listbox_hist.curselection()
        if not sel:
            return
        idx = sel[0]
        entrada = self.historial[idx]

        # Reconstruir homomorfismo temporal para mostrar
        homo_tmp = Homomorfismo()
        for s, v in entrada["reglas"].items():
            homo_tmp.agregar_regla(s, v)

        try:
            resultado = homo_tmp.aplicar(entrada["cadena"])
        except ValueError:
            return

        texto = formatear_resultado_completo(
            entrada["cadena"], entrada["reglas"], resultado
        )
        self._escribir_resultado(
            f"[Historial – {entrada['timestamp']}]\n\n" + texto,
            "exito" if resultado["exito"] else "error",
        )

    def _borrar_historial(self):
        """Elimina todas las entradas del historial."""
        if not self.historial:
            return
        if messagebox.askyesno("Confirmar", "¿Borrar todo el historial?"):
            self.historial.clear()
            self.listbox_hist.delete(0, "end")
            self.lbl_contador.config(text="0 transformaciones")

    # ==================================================================
    # Helpers de UI
    # ==================================================================

    def _escribir_resultado(self, texto: str, tag: str | None):
        """Escribe texto en el área de resultados con el color indicado."""
        self.txt_resultado.config(state="normal")
        self.txt_resultado.delete("1.0", "end")
        if texto:
            self.txt_resultado.insert("end", texto, tag or "")
        self.txt_resultado.config(state="disabled")

    def _mostrar_error(self, mensaje: str):
        """Muestra un mensaje de error en el área de resultados."""
        self._escribir_resultado(f"⚠  {mensaje}", "error")

    @staticmethod
    def _seccion_label(padre, texto: str):
        """Crea una etiqueta de sección con separador visual."""
        tk.Label(
            padre,
            text=f"  {texto}",
            font=(FONT_FAM, 10, "bold"),
            bg=ACCENT, fg=BTN_FG,
            anchor="w",
        ).pack(fill="x", pady=(6, 4))

    @staticmethod
    def _btn(padre, texto: str, comando, color: str,
             fg: str = BTN_FG, font_size: int = 10):
        """Crea un botón con estilo personalizado."""
        b = tk.Button(
            padre,
            text=texto,
            command=comando,
            font=(FONT_FAM, font_size, "bold"),
            bg=color, fg=fg,
            activebackground=color,
            activeforeground=fg,
            relief="flat",
            cursor="hand2",
            bd=0,
            padx=8, pady=4,
        )
        return b
