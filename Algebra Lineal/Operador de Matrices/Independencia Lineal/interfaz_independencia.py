"""
interfaz_independencia.py

Interfaz gráfica en español para comprobar independencia lineal de un conjunto de vectores.

Características:
- Permite seleccionar la dimensión (n) y añadir/eliminar vectores (columnas).
- Entrada de vectores como componentes separadas por comas o por campos individuales.
- Botón para comprobar independencia y mostrar resultado.
- Intenta usar ttkbootstrap para un aspecto moderno; si no está instalado, usa ttk estándar.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List
import importlib
import sys

try:
    # ttkbootstrap ofrece estilos modernos si está disponible. Cargamos dinámicamente
    # para evitar avisos de linters cuando no esté instalado.
    tb = importlib.import_module("ttkbootstrap")
    USE_BOOTSTRAP = True
except Exception:
    tb = None
    USE_BOOTSTRAP = False

from independenciaLineal import es_independiente, rango, obtener_relacion_dependencia, normalizar_a_enteros


class InterfazIndependencia(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Independencia Lineal — Interfaz")
        self.geometry("820x520")
        self.minsize(640, 420)
        # Si está ttkbootstrap disponible, aplicamos un tema opcional
        if USE_BOOTSTRAP:
            try:
                self.style = tb.Style(self)
            except Exception:
                self.style = ttk.Style()
        else:
            self.style = ttk.Style()

        self._build_ui()

    def _build_ui(self):
        # Layout principal: PanedWindow horizontal (panel izquierdo: opciones/entrada, derecho: vista/resultados)
        pw = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        pw.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left = ttk.Frame(pw)
        right = ttk.Frame(pw)
        pw.add(left, weight=1)
        pw.add(right, weight=2)

        frm = left
        self.columnconfigure(0, weight=1)

        # Controles superiores
        top = ttk.Frame(frm, padding=(6, 6))
        top.pack(fill=tk.X)

        ttk.Label(top, text="Dimensión (n):").pack(side=tk.LEFT)
        self.dim_var = tk.IntVar(value=3)
        dim_spin = ttk.Spinbox(top, from_=1, to=12, textvariable=self.dim_var, width=5)
        dim_spin.pack(side=tk.LEFT, padx=(6, 12))

        ttk.Button(top, text="＋ Añadir vector", command=self._añadir_vector).pack(side=tk.LEFT, padx=6)
        ttk.Button(top, text="— Eliminar último", command=self._eliminar_vector).pack(side=tk.LEFT, padx=6)
        ttk.Button(top, text="🔍 Comprobar independencia", command=self._calcular).pack(side=tk.LEFT, padx=6)

        # Área para vectores con scroll (scroll horizontal para columnas de vectores)
        lab = ttk.LabelFrame(frm, text="Vectores (cada fila = componente)")
        lab.pack(fill=tk.BOTH, expand=True, pady=8)

        canvas = tk.Canvas(lab)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        h_scroll = ttk.Scrollbar(lab, orient=tk.HORIZONTAL, command=canvas.xview)
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        canvas.configure(xscrollcommand=h_scroll.set)

        inner = ttk.Frame(canvas)
        inner_id = canvas.create_window((0, 0), window=inner, anchor='nw')

        def _on_configure(event):
            canvas.configure(scrollregion=canvas.bbox('all'))

        inner.bind('<Configure>', _on_configure)

        self.vectores_frame = inner
        # Lista de entradas: cada vector es una lista de Entry
        self.entradas: List[List[tk.Entry]] = []

        # Añadir 2 vectores iniciales
        self._añadir_vector()
        self._añadir_vector()

        # Panel derecho: instrucciones + resultado + entrada por texto
        right.pack_propagate(False)
        instr = ttk.Label(right, text="Instrucciones:\n- Introduce los componentes en cada campo.\n- Deja vacío para 0.\n- También puedes pegar un conjunto en 'Entrada rápida' (una línea por vector, componentes separados por comas).", justify=tk.LEFT)
        instr.pack(anchor='nw', padx=8, pady=8)

        # Entrada rápida (texto multi-linea)
        quick_frame = ttk.LabelFrame(right, text="Entrada rápida (pegar vectores)")
        quick_frame.pack(fill=tk.BOTH, expand=False, padx=8, pady=6)
        self.quick_text = tk.Text(quick_frame, height=6)
        self.quick_text.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        q_btns = ttk.Frame(quick_frame)
        q_btns.pack(fill=tk.X, padx=4, pady=(0,6))
        ttk.Button(q_btns, text="Importar entrada rápida →", command=self._importar_entrada_rapida).pack(side=tk.LEFT)
        ttk.Button(q_btns, text="Limpiar entrada rápida", command=lambda: self.quick_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=6)

        # Resultado
        self.result_var = tk.StringVar(value="")
        resultado_lbl = ttk.Label(right, textvariable=self.result_var, font=(None, 13, "bold"))
        resultado_lbl.pack(anchor='nw', padx=8, pady=12)

        # Información adicional: rango y relación (si procede)
        self.info_var = tk.StringVar(value="")
        info_lbl = ttk.Label(right, textvariable=self.info_var, justify=tk.LEFT)
        info_lbl.pack(anchor='nw', padx=8, pady=(0,12))

        # Botones de acción al pie
        footer = ttk.Frame(right)
        footer.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=8)
        ttk.Button(footer, text="🔁 Reset", command=self._reset).pack(side=tk.LEFT)
        ttk.Button(footer, text="💾 Guardar conjunto (copiar al portapapeles)", command=self._copiar_al_portapapeles).pack(side=tk.LEFT, padx=6)

    def _añadir_vector(self):
        n = self.dim_var.get()
        col_index = len(self.entradas)
        col_frame = ttk.Frame(self.vectores_frame, padding=6, relief=tk.RIDGE)
        col_frame.grid(row=0, column=col_index, padx=6, pady=6, sticky="n")
        ttk.Label(col_frame, text=f"v{col_index+1}", font=(None, 10, 'bold')).grid(row=0, column=0)
        entradas_col = []
        for i in range(n):
            e = ttk.Entry(col_frame, width=8)
            e.grid(row=i+1, column=0, pady=2)
            entradas_col.append(e)
        self.entradas.append(entradas_col)

    def _eliminar_vector(self):
        if not self.entradas:
            return
        entradas_col = self.entradas.pop()
        # destruir widgets
        for w in entradas_col:
            w.destroy()
        # el label y frame también quedan; simplificamos reconstruyendo la sección
        for child in self.vectores_frame.winfo_children():
            child.destroy()
        # reconstruir columnas existentes
        old = self.entradas[:]
        self.entradas = []
        for cols in old:
            # cols contiene entradas viejas; sólo reañadimos la columna vacía
            self._añadir_vector()

    def _leer_vectores(self) -> List[List[float]]:
        vects = []
        n = self.dim_var.get()
        for col in self.entradas:
            if len(col) != n:
                raise ValueError("La dimensión actual no coincide con el número de componentes")
            vec = []
            for e in col:
                txt = e.get().strip()
                if txt == "":
                    val = 0.0
                else:
                    try:
                        val = float(txt)
                    except ValueError:
                        raise ValueError(f"Valor no numérico: {txt}")
                vec.append(val)
            vects.append(vec)
        return vects

    def _importar_entrada_rapida(self):
        text = self.quick_text.get('1.0', tk.END).strip()
        if not text:
            messagebox.showinfo("Aviso", "No hay texto en la entrada rápida")
            return
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        # Inferir dimensión a partir de la primera línea
        parsed = []
        for ln in lines:
            parts = [p.strip() for p in ln.replace(';', ',').split(',') if p.strip()]
            try:
                nums = [float(p) for p in parts]
            except ValueError:
                messagebox.showerror("Error", f"No se pudo parsear la línea: {ln}")
                return
            parsed.append(nums)
        # Verificar igualdad de dimensiones
        dim = len(parsed[0])
        for v in parsed:
            if len(v) != dim:
                messagebox.showerror("Error", "Todas las líneas deben tener la misma cantidad de componentes")
                return
        # Ajustar spin y reconstruir entradas
        self.dim_var.set(dim)
        # limpiar entradas existentes
        for child in self.vectores_frame.winfo_children():
            child.destroy()
        self.entradas = []
        for vec in parsed:
            self._añadir_vector()
            # rellenar la última columna con los valores
            for i, val in enumerate(vec):
                self.entradas[-1][i].delete(0, tk.END)
                self.entradas[-1][i].insert(0, str(val))
        self.result_var.set(f"Importados {len(parsed)} vectores — listo para comprobar")

    def _reset(self):
        # reset a 2 vectores y dim 3
        self.dim_var.set(3)
        for child in self.vectores_frame.winfo_children():
            child.destroy()
        self.entradas = []
        self._añadir_vector()
        self._añadir_vector()
        self.quick_text.delete('1.0', tk.END)
        self.result_var.set("")

    def _copiar_al_portapapeles(self):
        vects = self._leer_vectores()
        # copiar como líneas con comas
        s = '\n'.join(','.join(str(x) for x in v) for v in vects)
        self.clipboard_clear()
        self.clipboard_append(s)
        self.result_var.set("Conjunto copiado al portapapeles")


    def _calcular(self):
        try:
            vects = self._leer_vectores()
            if not vects:
                messagebox.showinfo("Aviso", "No hay vectores para evaluar")
                return
            indep = es_independiente(vects)
            # mostrar rango
            # construir la matriz filas para rango
            n = len(vects[0])
            matrix_filas = [[float(v[j]) for v in vects] for j in range(n)]
            rank_val = rango(matrix_filas)
            if indep:
                self.result_var.set("Resultado: Linealmente independientes ✅")
                self.info_var.set(f"Rango = {rank_val} (número de vectores = {len(vects)})")
            else:
                self.result_var.set("Resultado: Linealmente dependientes ❌")
                self.info_var.set(f"Rango = {rank_val} (menos que el número de vectores = {len(vects)})")
                # obtener una relación de dependencia
                rel = obtener_relacion_dependencia(vects)
                if rel is not None:
                    # formatear coeficientes reales
                    coef_str = ', '.join(f"{c:.3g}" for c in rel)
                    # intentar normalizar a enteros
                    ints = normalizar_a_enteros(rel)
                    if ints is not None:
                        eq_parts = []
                        for j, k in enumerate(ints, start=1):
                            if k == 0:
                                continue
                            sign = '+' if k > 0 else '-'
                            coeff = abs(k)
                            if coeff == 1:
                                term = f"{sign} v{j}"
                            else:
                                term = f"{sign} {coeff}*v{j}"
                            eq_parts.append(term)
                        # juntar: si el primer término tiene + eliminar el + inicial
                        if eq_parts:
                            first = eq_parts[0]
                            if first.startswith('+ '):
                                eq_parts[0] = first[2:]
                            elif first.startswith('+'):
                                eq_parts[0] = first[1:]
                        equation = ' '.join(eq_parts) + ' = 0'
                        self.info_var.set(self.info_var.get() + f"\nRelación: {equation}")
                    else:
                        self.info_var.set(self.info_var.get() + "\nRelación no trivial (coef reales): [" + coef_str + "]")
        except Exception as e:
            messagebox.showerror("Error", str(e))


def ejecutar():
    app = InterfazIndependencia()
    app.mainloop()


if __name__ == "__main__":
    ejecutar()
