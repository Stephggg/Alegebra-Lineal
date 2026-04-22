"""
VectorTool_GUI.py

Programa completo (sin dependencias externas) con interfaz Tkinter para realizar
operaciones con vectores según la presentación "Ecuaciones Vectoriales".

Características:
- Operaciones básicas: suma, resta, multiplicación escalar, igualdad, distancia.
- Producto punto, norma, normalización, ángulo (en grados / radianes), proyección.
- Producto cruz (solo para R3), triple producto mixto.
- Combinaciones lineales: expresar un vector como combinación de una lista de vectores
  (resuelve sistema por eliminación gaussiana implementada).
- Dependencia / independencia lineal, rango, span (comprobación de generación).
- Gram-Schmidt (orhtonormalización) y base ortonormal.
- Entrada flexible: vectores como listas separadas por comas o espacios: "1, 2, -3" o "1 2 -3".
- Validación robusta de entradas, mensajes de error claros.
- Guardar/abrir conjuntos de vectores en JSON.
- Pequeño panel de pruebas unitarias (auto comprobación) que se ejecuta con --test.

Cómo usar:
- Requisitos: Python 3.8+ (no necesita librerías externas).
- Ejecutar: python VectorTool_GUI.py
- Interfaz: ingresa vectores en los campos (uno o dos vectores según la operación),
  selecciona operación y pulsa "Calcular".

Hecho por: ChatGPT (Código didáctico, puede adaptarse según tus necesidades).
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
import json
import copy

# -------------------------- Utilidades matemáticas ---------------------------

def parse_vector(text):
    """Parses a vector from string like '1, 2, -3' or '1 2 -3'. Returns list of floats."""
    if text is None:
        raise ValueError("Entrada vacía")
    s = text.strip()
    if s == "":
        raise ValueError("Entrada vacía")
    # Replace commas with spaces and split
    parts = s.replace(',', ' ').split()
    vals = []
    for p in parts:
        try:
            vals.append(float(p))
        except Exception:
            raise ValueError(f"No se pudo interpretar '{p}' como número.")
    return vals


def vectors_same_dim(*vecs):
    if len(vecs) == 0:
        return True
    n = len(vecs[0])
    return all(len(v) == n for v in vecs)


def add(u, v):
    if not vectors_same_dim(u, v):
        raise ValueError("Dimensiones diferentes")
    return [a + b for a, b in zip(u, v)]


def sub(u, v):
    if not vectors_same_dim(u, v):
        raise ValueError("Dimensiones diferentes")
    return [a - b for a, b in zip(u, v)]


def scalar_mul(c, u):
    return [c * x for x in u]


def dot(u, v):
    if not vectors_same_dim(u, v):
        raise ValueError("Dimensiones diferentes para producto punto")
    return sum(a * b for a, b in zip(u, v))


def norm(u):
    return math.sqrt(dot(u, u))


def normalize(u):
    n = norm(u)
    if n == 0:
        raise ValueError("No se puede normalizar el vector cero")
    return [x / n for x in u]


def angle_between(u, v, degrees=True):
    if not vectors_same_dim(u, v):
        raise ValueError("Dimensiones diferentes")
    du = norm(u)
    dv = norm(v)
    if du == 0 or dv == 0:
        raise ValueError("Ángulo indefinido con vector cero")
    cosang = dot(u, v) / (du * dv)
    # corregir errores numéricos
    cosang = max(-1.0, min(1.0, cosang))
    ang = math.acos(cosang)
    return math.degrees(ang) if degrees else ang


def projection(u, v):
    """Proyección de u sobre v: proj_v(u)"""
    if norm(v) == 0:
        raise ValueError("Proyección sobre vector cero indefinida")
    coef = dot(u, v) / dot(v, v)
    return scalar_mul(coef, v)


def cross(u, v):
    if len(u) != 3 or len(v) != 3:
        raise ValueError("Producto cruz solo definido para R^3")
    return [u[1]*v[2] - u[2]*v[1],
            u[2]*v[0] - u[0]*v[2],
            u[0]*v[1] - u[1]*v[0]]


def is_zero_vector(u, tol=1e-9):
    return all(abs(x) <= tol for x in u)

# ------------------------ Eliminación Gauss (sin numpy) ----------------------

def deepcopy_matrix(M):
    return [row[:] for row in M]


def gauss_jordan(A, b=None, tol=1e-12):
    """
    Resuelve sistemas A x = b usando eliminación Gauss-Jordan.
    A: lista de listas (m x n). Si b es None, se transforma A a su RREF y se devuelve (R, None).
    Si b dado, devuelve solución (x) si hay solución única, o None si infinitas soluciones (devuelve una base del espacio solución) o lanza ValueError si inconsistente.
    """
    M = deepcopy_matrix(A)
    m = len(M)
    if m == 0:
        return [] if b is None else []
    n = len(M[0])
    if b is not None:
        # construir matriz aumentada
        if len(b) != m:
            raise ValueError("Dimensiones incompatibles b")
        for i in range(m):
            M[i] = M[i] + [b[i]]
        n += 1

    # RREF
    row = 0
    pivots = []
    for col in range(n - (1 if b is not None else 0)):
        # buscar pivote
        sel = None
        for r in range(row, m):
            if abs(M[r][col]) > tol:
                sel = r
                break
        if sel is None:
            continue
        # swap
        M[row], M[sel] = M[sel], M[row]
        # normalize
        piv = M[row][col]
        M[row] = [val / piv for val in M[row]]
        # eliminate
        for r in range(m):
            if r != row:
                factor = M[r][col]
                if abs(factor) > tol:
                    M[r] = [rv - factor * rv2 for rv, rv2 in zip(M[r], M[row])]
        pivots.append((row, col))
        row += 1
        if row == m:
            break

    if b is None:
        return M

    # Check for inconsistency
    for r in range(m):
        if all(abs(M[r][c]) < tol for c in range(n-1)) and abs(M[r][n-1]) > tol:
            raise ValueError("Sistema inconsistente")

    # identify pivot columns
    pivot_cols = [c for (r, c) in pivots]
    free_cols = [c for c in range(n-1) if c not in pivot_cols]

    if len(pivots) == n-1:
        # solución única
        x = [0.0] * (n-1)
        for r, c in pivots:
            x[c] = M[r][n-1]
        return x
    else:
        # infinitas soluciones: expresarlo en parámetros
        # construiremos una solución particular y una base del espacio nulo
        particular = [0.0] * (n-1)
        for r, c in pivots:
            particular[c] = M[r][n-1]
        basis = []
        for free in free_cols:
            vec = [0.0] * (n-1)
            vec[free] = 1.0
            for r, c in pivots:
                vec[c] = -M[r][free]
            basis.append(vec)
        return (particular, basis)

# --------------------- Combinación lineal / Span / Dependencia ----------------

def can_generate(b, vectors):
    # construir matriz con columnas vectores
    if len(vectors) == 0:
        return is_zero_vector(b)
    if not all(len(v) == len(b) for v in vectors):
        raise ValueError("Dimensiones incompatibles")
    # matriz aumentada con vectores como columnas -> convertimos a filas para el solver
    # Queremos A x = b, donde A es m x n (column vectors) -> construimos A rows
    m = len(b)
    n = len(vectors)
    A = [[vectors[j][i] for j in range(n)] for i in range(m)]
    res = gauss_jordan(A, b)
    return res


def rank_of_matrix(A, tol=1e-12):
    # A es lista de filas
    R = gauss_jordan(A)
    # contar filas no nulas
    rank = 0
    for row in R:
        if any(abs(x) > tol for x in row):
            rank += 1
    return rank


def is_linearly_independent(vectors):
    if len(vectors) == 0:
        return True
    m = len(vectors[0])
    A = [[v[j] for v in vectors] for j in range(m)]
    r = rank_of_matrix(A)
    return r == len(vectors)

# --------------------------- Gram-Schmidt ----------------------------------

def gram_schmidt(vectors):
    if len(vectors) == 0:
        return []
    if not vectors_same_dim(*vectors):
        raise ValueError("Dimensiones diferentes")
    orth = []
    for v in vectors:
        w = v[:]
        for u in orth:
            proj = projection(w, u)
            w = sub(w, proj)
        if not is_zero_vector(w):
            orth.append(w)
    # normalizar
    ortho_norm = [normalize(u) for u in orth]
    return ortho_norm

# ---------------------------- GUI Principal --------------------------------

class VectorToolApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VectorTool - Operaciones con vectores")
        self.geometry("900x600")
        self.create_widgets()
        self.recent_vectors = []

    def create_widgets(self):
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill=tk.BOTH, expand=True)

        # Panel de entrada
        left = ttk.Frame(frm)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        ttk.Label(left, text="Vector A:").pack(anchor=tk.W)
        self.entry_a = ttk.Entry(left, width=40)
        self.entry_a.pack(fill=tk.X)

        ttk.Label(left, text="Vector B (opcional):").pack(anchor=tk.W, pady=(10,0))
        self.entry_b = ttk.Entry(left, width=40)
        self.entry_b.pack(fill=tk.X)

        ttk.Label(left, text="Lista de vectores (una por línea) - para combinaciones/Gram-Schmidt:").pack(anchor=tk.W, pady=(10,0))
        self.text_list = tk.Text(left, width=40, height=12)
        self.text_list.pack()

        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill=tk.X, pady=8)
        ttk.Button(btn_frame, text="Agregar A a recientes", command=self.add_recent_a).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Limpiar", command=self.clear_inputs).pack(side=tk.RIGHT)

        # Panel central: operaciones
        center = ttk.Frame(frm)
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Label(center, text="Operación:").pack(anchor=tk.W)
        self.op_var = tk.StringVar(value="Suma")
        ops = [
            "Suma", "Resta", "Multiplicación escalar", "Producto punto", "Producto cruz (R3)",
            "Norma (longitud)", "Normalizar", "Ángulo (grados)", "Proyección A sobre B",
            "Distancia", "Igualdad", "Combinación lineal (A con lista)", "¿Genera B? (span)",
            "Dependencia lineal (lista)", "Rank (rango)", "Gram-Schmidt (lista)", "Triple producto mixto"
        ]
        self.op_menu = ttk.Combobox(center, values=ops, textvariable=self.op_var, state='readonly')
        self.op_menu.pack(fill=tk.X)

        ttk.Label(center, text="Parámetros (si aplica):").pack(anchor=tk.W, pady=(8,0))
        self.param_entry = ttk.Entry(center)
        self.param_entry.pack(fill=tk.X)

        calc_btn = ttk.Button(center, text="Calcular", command=self.calculate)
        calc_btn.pack(pady=10)

        # Panel de resultados
        right = ttk.Frame(frm)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        ttk.Label(right, text="Resultado:").pack(anchor=tk.W)
        self.result_text = tk.Text(right, width=50, height=25, state=tk.DISABLED)
        self.result_text.pack(fill=tk.BOTH, expand=True)

        io_frame = ttk.Frame(right)
        io_frame.pack(fill=tk.X, pady=6)
        ttk.Button(io_frame, text="Guardar lista", command=self.save_list).pack(side=tk.LEFT)
        ttk.Button(io_frame, text="Abrir lista", command=self.open_list).pack(side=tk.LEFT, padx=6)
        ttk.Button(io_frame, text="Ver recientes", command=self.show_recent).pack(side=tk.RIGHT)

    # ---------- acciones GUI ----------
    def add_recent_a(self):
        try:
            v = parse_vector(self.entry_a.get())
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.recent_vectors.append(v)
        messagebox.showinfo("Hecho", "Vector agregado a recientes")

    def clear_inputs(self):
        self.entry_a.delete(0, tk.END)
        self.entry_b.delete(0, tk.END)
        self.text_list.delete('1.0', tk.END)
        self.result_text.configure(state=tk.NORMAL)
        self.result_text.delete('1.0', tk.END)
        self.result_text.configure(state=tk.DISABLED)

    def save_list(self):
        text = self.text_list.get('1.0', tk.END).strip()
        lines = [line for line in text.splitlines() if line.strip()]
        vectors = []
        try:
            for line in lines:
                vectors.append(parse_vector(line))
        except Exception as e:
            messagebox.showerror("Error en lista", str(e))
            return
        path = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON', '*.json')])
        if not path:
            return
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(vectors, f, indent=2)
        messagebox.showinfo("Guardado", f"Lista guardada en {path}")

    def open_list(self):
        path = filedialog.askopenfilename(filetypes=[('JSON', '*.json')])
        if not path:
            return
        with open(path, 'r', encoding='utf-8') as f:
            vectors = json.load(f)
        self.text_list.delete('1.0', tk.END)
        for v in vectors:
            self.text_list.insert(tk.END, ' '.join(map(str, v)) + '\n')
        messagebox.showinfo("Cargado", f"Lista cargada desde {path}")

    def show_recent(self):
        if not self.recent_vectors:
            messagebox.showinfo("Recientes", "No hay vectores recientes")
            return
        s = '\n'.join(','.join(map(str, v)) for v in self.recent_vectors[-10:])
        messagebox.showinfo("Recientes", s)

    def append_result(self, text):
        self.result_text.configure(state=tk.NORMAL)
        self.result_text.insert(tk.END, text + '\n')
        self.result_text.configure(state=tk.DISABLED)

    def calculate(self):
        op = self.op_var.get()
        a_text = self.entry_a.get().strip()
        b_text = self.entry_b.get().strip()
        list_text = self.text_list.get('1.0', tk.END).strip()
        try:
            A = parse_vector(a_text) if a_text else None
            B = parse_vector(b_text) if b_text else None
        except Exception as e:
            messagebox.showerror("Error", f"Error al parsear vectores: {e}")
            return
        vectors = []
        if list_text:
            for line in list_text.splitlines():
                if line.strip():
                    try:
                        vectors.append(parse_vector(line))
                    except Exception as e:
                        messagebox.showerror("Error lista", f"En la lista: {e}")
                        return
        param = self.param_entry.get().strip()

        try:
            if op == 'Suma':
                res = add(A, B)
                self.append_result(f"A + B = {res}")
            elif op == 'Resta':
                res = sub(A, B)
                self.append_result(f"A - B = {res}")
            elif op == 'Multiplicación escalar':
                if param == '':
                    raise ValueError('Ingrese el escalar en "Parámetros"')
                c = float(param)
                res = scalar_mul(c, A)
                self.append_result(f"{c} * A = {res}")
            elif op == 'Producto punto':
                res = dot(A, B)
                self.append_result(f"A · B = {res}")
            elif op == 'Producto cruz (R3)':
                res = cross(A, B)
                self.append_result(f"A x B = {res}")
            elif op == 'Norma (longitud)':
                res = norm(A)
                self.append_result(f"||A|| = {res}")
            elif op == 'Normalizar':
                res = normalize(A)
                self.append_result(f"A normalized = {res}")
            elif op == 'Ángulo (grados)':
                res = angle_between(A, B, degrees=True)
                self.append_result(f"Ángulo entre A y B = {res} grados")
            elif op == 'Proyección A sobre B':
                res = projection(A, B)
                self.append_result(f"Proyección de A sobre B = {res}")
            elif op == 'Distancia':
                if not vectors_same_dim(A, B):
                    raise ValueError('Dimensiones diferentes')
                d = norm(sub(A, B))
                self.append_result(f"Distancia(A,B) = {d}")
            elif op == 'Igualdad':
                eq = A == B
                self.append_result(f"A == B ? {eq}")
            elif op == 'Combinación lineal (A con lista)':
                if not vectors:
                    raise ValueError('Proporcione la lista de vectores')
                res = can_generate(A, vectors)
                self.append_result(f"Resultado: {res}")
            elif op == '¿Genera B? (span)':
                if not vectors:
                    raise ValueError('Proporcione la lista de vectores')
                res = can_generate(B, vectors)
                self.append_result(f"¿B está en el span de la lista? {res}")
            elif op == 'Dependencia lineal (lista)':
                if not vectors:
                    raise ValueError('Proporcione la lista de vectores')
                indep = is_linearly_independent(vectors)
                self.append_result(f"Independencia lineal? {indep}")
            elif op == 'Rank (rango)':
                if not vectors:
                    raise ValueError('Proporcione la lista de vectores')
                m = len(vectors[0])
                A_mat = [[v[j] for v in vectors] for j in range(m)]
                r = rank_of_matrix(A_mat)
                self.append_result(f"Rango = {r}")
            elif op == 'Gram-Schmidt (lista)':
                if not vectors:
                    raise ValueError('Proporcione la lista de vectores')
                gs = gram_schmidt(vectors)
                self.append_result(f"Base ortonormal (Gram-Schmidt):\n")
                for vec in gs:
                    self.append_result(str(vec))
            elif op == 'Triple producto mixto':
                # A · (B x C) espera que la lista tenga C en la primera línea
                if len(vectors) < 1 or B is None or A is None:
                    raise ValueError('Proporcione A, B y en la lista el vector C (primera línea)')
                C = vectors[0]
                res = dot(A, cross(B, C))
                self.append_result(f"A · (B x C) = {res}")
            else:
                self.append_result('Operación no implementada')
        except Exception as e:
            messagebox.showerror('Error', str(e))

# ------------------------------ Unit tests ---------------------------------

def _unit_tests():
    # pruebas simples para validar funciones centrales
    a = [1,2,3]
    b = [4,-5,6]
    assert add(a,b) == [5,-3,9]
    assert sub(b,a) == [3,-7,3]
    assert dot(a,b) == 1*4 + 2*(-5) + 3*6
    assert cross(a,b) == [2*6 - 3*(-5), 3*4 - 1*6, 1*(-5) - 2*4]
    assert abs(norm(a) - math.sqrt(14)) < 1e-9
    p = projection(a,b)
    # p debe ser paralelo a b: p = k b
    k = p[0]/b[0] if b[0] != 0 else None
    if k is not None:
        assert all(abs(p_i - k*b_i) < 1e-9 for p_i, b_i in zip(p, b))
    # gauss simple
    A = [[2,1],[1,3]]
    x = gauss_jordan(A, [1,4])
    # resolver manualmente
    # 2x + y = 1; x + 3y = 4 -> x = -1, y = 1
    assert all(abs(xi - yi) < 1e-9 for xi, yi in zip(x, [-1,1]))
    print('Tests unitarios pasaron OK')

# ------------------------------ Entrada ------------------------------------

if __name__ == '__main__':
    import sys
    if '--test' in sys.argv:
        _unit_tests()
        sys.exit(0)
    app = VectorToolApp()
    app.mainloop()
