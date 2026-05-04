import customtkinter as ctk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib
matplotlib.use("TkAgg")

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG_DARK  = "#0F1117"
CARD     = "#1A1D2E"
ACCENT   = "#6C63FF"
ACCENT2  = "#FF6584"
GREEN    = "#43E97B"
TEXT     = "#E8E8F0"
TEXT_DIM = "#7B7F9E"

def funcion_lineal(m, b):
    return lambda x: m * x + b

def validar_entradas(m_str, b_str, x_min_str, x_max_str):
    errores = []
    valores = {}

    for nombre, val in [("Pendiente (m)", m_str), ("Termino b", b_str),
                        ("X minimo", x_min_str), ("X maximo", x_max_str)]:
        val = val.strip()
        if val == "" or val in ("-", "."):
            errores.append(f"{nombre}: campo vacio o incompleto")
            continue
        try:
            valores[nombre] = float(val)
        except ValueError:
            errores.append(f"{nombre}: '{val}' no es un numero valido")

    if not errores:
        if valores.get("X minimo", 0) >= valores.get("X maximo", 1):
            errores.append("X minimo debe ser menor que X maximo")

    return errores, valores

class AppFuncionLineal(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Graficador de Funciones Lineales")
        self.geometry("1000x660")
        self.resizable(True, True)
        self.configure(fg_color=BG_DARK)

        self.historial = []
        self.colores   = ["#6C63FF", "#FF6584", "#43E97B", "#F9C74F",
                        "#4CC9F0", "#FF9F1C", "#E9C46A", "#E76F51"]
        self.color_idx = 0

        self._build_ui()

    def _build_ui(self):
        hdr = ctk.CTkFrame(self, fg_color=ACCENT, corner_radius=0, height=64)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="  Graficador  f(x) = mx + b",
                    font=ctk.CTkFont("Helvetica", 20, "bold"),
                    text_color="white").pack(side="left", padx=20)
        ctk.CTkLabel(hdr, text="Funciones Lineales  |  numpy + matplotlib + customtkinter",
                    font=ctk.CTkFont("Helvetica", 10),
                    text_color="#D0CCFF").pack(side="right", padx=20)

        body = ctk.CTkFrame(self, fg_color=BG_DARK, corner_radius=0)
        body.pack(fill="both", expand=True, padx=16, pady=12)
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_panel_izquierdo(body)
        self._build_panel_grafica(body)

    def _build_panel_izquierdo(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=12, width=280)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        panel.pack_propagate(False)

        ctk.CTkLabel(panel, text="Parametros de la funcion",
                    font=ctk.CTkFont("Helvetica", 13, "bold"),
                    text_color=TEXT).pack(padx=20, pady=(18, 4), anchor="w")
        self._sep(panel)

        ctk.CTkLabel(panel, text="Pendiente  m",
                    font=ctk.CTkFont("Helvetica", 11),
                    text_color=TEXT_DIM).pack(padx=20, pady=(12, 2), anchor="w")
        self.entry_m = ctk.CTkEntry(panel, placeholder_text="Ej: 2  o  -0.5",
                                    height=38, corner_radius=8,
                                    border_color=ACCENT, border_width=1)
        self.entry_m.pack(padx=20, fill="x")

        ctk.CTkLabel(panel, text="Termino independiente  b",
                    font=ctk.CTkFont("Helvetica", 11),
                    text_color=TEXT_DIM).pack(padx=20, pady=(10, 2), anchor="w")
        self.entry_b = ctk.CTkEntry(panel, placeholder_text="Ej: 3  o  -1",
                                    height=38, corner_radius=8,
                                    border_color=ACCENT, border_width=1)
        self.entry_b.pack(padx=20, fill="x")

        self._sep(panel)

        ctk.CTkLabel(panel, text="Rango de X",
                    font=ctk.CTkFont("Helvetica", 13, "bold"),
                    text_color=TEXT).pack(padx=20, pady=(10, 4), anchor="w")

        fila_rango = ctk.CTkFrame(panel, fg_color="transparent")
        fila_rango.pack(padx=20, fill="x")
        fila_rango.columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(fila_rango, text="X min", text_color=TEXT_DIM,
                    font=ctk.CTkFont("Helvetica", 10)).grid(row=0, column=0, sticky="w", pady=(0,2))
        ctk.CTkLabel(fila_rango, text="X max", text_color=TEXT_DIM,
                    font=ctk.CTkFont("Helvetica", 10)).grid(row=0, column=1, sticky="w", pady=(0,2), padx=(8,0))

        self.entry_xmin = ctk.CTkEntry(fila_rango, placeholder_text="-10",
                                        height=36, corner_radius=8,
                                        border_color=ACCENT, border_width=1)
        self.entry_xmin.grid(row=1, column=0, sticky="ew")
        self.entry_xmin.insert(0, "-10")

        self.entry_xmax = ctk.CTkEntry(fila_rango, placeholder_text="10",
                                        height=36, corner_radius=8,
                                        border_color=ACCENT, border_width=1)
        self.entry_xmax.grid(row=1, column=1, sticky="ew", padx=(8, 0))
        self.entry_xmax.insert(0, "10")

        self._sep(panel)

        ctk.CTkLabel(panel, text="Opciones de la grafica",
                    font=ctk.CTkFont("Helvetica", 13, "bold"),
                    text_color=TEXT).pack(padx=20, pady=(10, 6), anchor="w")

        self.var_grid   = ctk.BooleanVar(value=True)
        self.var_legend = ctk.BooleanVar(value=True)
        self.var_puntos = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(panel, text="Mostrar cuadricula",
                        variable=self.var_grid,
                        text_color=TEXT, fg_color=ACCENT,
                        hover_color=ACCENT2).pack(padx=20, pady=2, anchor="w")
        ctk.CTkCheckBox(panel, text="Mostrar leyenda",
                        variable=self.var_legend,
                        text_color=TEXT, fg_color=ACCENT,
                        hover_color=ACCENT2).pack(padx=20, pady=2, anchor="w")
        ctk.CTkCheckBox(panel, text="Marcar puntos",
                        variable=self.var_puntos,
                        text_color=TEXT, fg_color=ACCENT,
                        hover_color=ACCENT2).pack(padx=20, pady=2, anchor="w")

        self._sep(panel)

        ctk.CTkButton(panel, text="Graficar f(x)",
                    height=42, corner_radius=10,
                    fg_color=ACCENT, hover_color=ACCENT2,
                    font=ctk.CTkFont("Helvetica", 13, "bold"),
                    command=self.graficar).pack(padx=20, pady=(12, 4), fill="x")

        ctk.CTkButton(panel, text="Agregar otra funcion",
                    height=36, corner_radius=10,
                    fg_color=CARD, hover_color="#2A2D45",
                    border_color=ACCENT, border_width=1,
                    font=ctk.CTkFont("Helvetica", 11, "bold"),
                    command=self.agregar_funcion).pack(padx=20, pady=4, fill="x")

        ctk.CTkButton(panel, text="Limpiar grafica",
                    height=36, corner_radius=10,
                    fg_color=CARD, hover_color="#2A2D45",
                    border_color="#3A3D5C", border_width=1,
                    font=ctk.CTkFont("Helvetica", 11),
                    text_color=TEXT_DIM,
                    command=self.limpiar).pack(padx=20, pady=(4, 12), fill="x")

        self.lbl_estado = ctk.CTkLabel(panel, text="", wraplength=240,
                                        font=ctk.CTkFont("Helvetica", 10),
                                        text_color=ACCENT2)
        self.lbl_estado.pack(padx=20, pady=(0, 10))

        self._sep(panel)
        ctk.CTkLabel(panel, text="Funciones graficadas",
                    font=ctk.CTkFont("Helvetica", 11, "bold"),
                    text_color=TEXT_DIM).pack(padx=20, pady=(8, 4), anchor="w")
        self.txt_historial = ctk.CTkTextbox(panel, height=80, corner_radius=8,
                                            fg_color="#0F1117",
                                            text_color=GREEN,
                                            font=ctk.CTkFont("Courier", 10))
        self.txt_historial.pack(padx=20, pady=(0, 16), fill="x")
        self.txt_historial.configure(state="disabled")

    def _build_panel_grafica(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=12)
        panel.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(panel, text="Grafica",
                    font=ctk.CTkFont("Helvetica", 13, "bold"),
                    text_color=TEXT).pack(padx=20, pady=(14, 8), anchor="w")

        self.fig, self.ax = plt.subplots(figsize=(6.2, 5.2), dpi=96)
        self.fig.patch.set_facecolor("#1A1D2E")
        self._estilizar_ax()

        self.canvas = FigureCanvasTkAgg(self.fig, master=panel)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.canvas.draw()

    def _sep(self, parent):
        ctk.CTkFrame(parent, height=1, fg_color="#3A3D5C",
                    corner_radius=0).pack(fill="x", padx=16, pady=4)

    def _estilizar_ax(self):
        self.ax.set_facecolor("#0F1117")
        self.ax.tick_params(colors=TEXT_DIM, labelsize=9)
        self.ax.spines["bottom"].set_color("#3A3D5C")
        self.ax.spines["top"].set_color("#3A3D5C")
        self.ax.spines["left"].set_color("#3A3D5C")
        self.ax.spines["right"].set_color("#3A3D5C")
        self.ax.title.set_color(TEXT)
        self.ax.xaxis.label.set_color(TEXT_DIM)
        self.ax.yaxis.label.set_color(TEXT_DIM)
        self.ax.axhline(0, color="#3A3D5C", linewidth=0.8)
        self.ax.axvline(0, color="#3A3D5C", linewidth=0.8)

    def _leer_entradas(self):
        return (self.entry_m.get(),
                self.entry_b.get(),
                self.entry_xmin.get(),
                self.entry_xmax.get())

    def _set_estado(self, msg, color=ACCENT2):
        self.lbl_estado.configure(text=msg, text_color=color)

    def _actualizar_historial(self):
        self.txt_historial.configure(state="normal")
        self.txt_historial.delete("1.0", "end")
        for m, b, col in self.historial:
            signo = "+" if b >= 0 else "-"
            self.txt_historial.insert("end",
                f"f(x) = {m}x {signo} {abs(b)}\n")
        self.txt_historial.configure(state="disabled")

    def _redibujar(self):
        self.ax.clear()
        self._estilizar_ax()

        xmin = float(self.entry_xmin.get())
        xmax = float(self.entry_xmax.get())
        x    = np.linspace(xmin, xmax, 400)

        for m, b, color in self.historial:
            f  = funcion_lineal(m, b)
            y  = f(x)
            signo = "+" if b >= 0 else "-"
            label = f"f(x) = {m}x {signo} {abs(b)}"
            estilo = "o--" if self.var_puntos.get() else "-"
            self.ax.plot(x, y, estilo, color=color, linewidth=2,
                        label=label, markersize=4)

        self.ax.set_xlabel("x", fontsize=10)
        self.ax.set_ylabel("f(x)", fontsize=10)

        if len(self.historial) == 1:
            m, b, _ = self.historial[0]
            signo = "+" if b >= 0 else "-"
            self.ax.set_title(f"f(x) = {m}x {signo} {abs(b)}", fontsize=12, pad=10)
        else:
            self.ax.set_title(f"Funciones lineales ({len(self.historial)})", fontsize=12, pad=10)

        if self.var_grid.get():
            self.ax.grid(True, color="#2A2D45", linestyle="--", linewidth=0.6)

        if self.var_legend.get() and self.historial:
            self.ax.legend(loc="best", fontsize=9,
                                facecolor="#1A1D2E", edgecolor="#3A3D5C",
                                labelcolor=TEXT)

        self.fig.tight_layout()
        self.canvas.draw()

    def graficar(self):
        m_s, b_s, xmin_s, xmax_s = self._leer_entradas()
        errores, _ = validar_entradas(m_s, b_s, xmin_s, xmax_s)

        if errores:
            self._set_estado("Errores encontrados:\n" + "\n".join(f"• {e}" for e in errores))
            return

        m    = float(m_s)
        b    = float(b_s)
        color = self.colores[0]
        self.historial = [(m, b, color)]
        self.color_idx = 1

        self._set_estado("Graficado correctamente.", color=GREEN)
        self._actualizar_historial()
        self._redibujar()

    def agregar_funcion(self):
        m_s, b_s, xmin_s, xmax_s = self._leer_entradas()
        errores, _ = validar_entradas(m_s, b_s, xmin_s, xmax_s)

        if errores:
            self._set_estado("Errores encontrados:\n" + "\n".join(f"• {e}" for e in errores))
            return

        m     = float(m_s)
        b     = float(b_s)
        color = self.colores[self.color_idx % len(self.colores)]
        self.color_idx += 1
        self.historial.append((m, b, color))

        self._set_estado(f"Funcion agregada. Total: {len(self.historial)}", color=GREEN)
        self._actualizar_historial()
        self._redibujar()

    def limpiar(self):
        self.historial.clear()
        self.color_idx = 0
        self.ax.clear()
        self._estilizar_ax()
        self.fig.tight_layout()
        self.canvas.draw()
        self._set_estado("")
        self.txt_historial.configure(state="normal")
        self.txt_historial.delete("1.0", "end")
        self.txt_historial.configure(state="disabled")
        self.entry_m.delete(0, "end")
        self.entry_b.delete(0, "end")

if __name__ == "__main__":
    app = AppFuncionLineal()
    app.mainloop()