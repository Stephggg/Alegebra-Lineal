"""
cramer.py
Solución en un solo archivo:
- determinant(matrix): cálculo por cofactores (recursivo, con casos base)
- solve_cramer(A, b): aplica la regla de Cramer
- Interfaz Tkinter elegante para:
  * construir matrices (nxn) y vector independiente (b)
  * calcular determinante
  * resolver por Cramer
  * mostrar paso a paso (determinantes y proceso de Cramer)
"""
from tkinter import Tk, StringVar, IntVar, N, S, E, W
from tkinter import messagebox
from tkinter import font as tkfont
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from fractions import Fraction
import copy
import math

# -------------------------
# UTILIDADES
# -------------------------
def to_float(x):
    try:
        return float(x)
    except Exception:
        raise ValueError(f"Valor no numérico: '{x}'")

def nice_fraction(x, max_denom=1000000):
    try:
        frac = Fraction(x).limit_denominator(max_denom)
        if abs(frac - x) < 1e-12:
            return str(frac)
    except Exception:
        pass
    return f"{x:.8g}"

# -------------------------
# LÓGICA: determinante por cofactores (con pasos)
# -------------------------
def matrix_to_str(matrix, fmt=None):
    """Devuelve una representación alineada de la matriz (líneas como strings)."""
    fmt = fmt or nice_fraction
    if not matrix:
        return ["[ ]"]
    # convertir elementos a strings
    rows_s = [[fmt(x) for x in row] for row in matrix]
    ncols = max(len(r) for r in rows_s)
    widths = [max(len(rows_s[r][c]) if c < len(rows_s[r]) else 0 for r in range(len(rows_s))) for c in range(ncols)]
    lines = []
    for r in rows_s:
        pieces = []
        for c, val in enumerate(r):
            w = widths[c]
            pieces.append(val.rjust(w))
        lines.append("| " + "  ".join(pieces) + " |")
    return lines

def _is_zero(x, eps=1e-12):
    try:
        return abs(float(x)) < eps
    except Exception:
        return False

def determinant_steps(matrix, depth=0):
    """
    Calcula determinante y devuelve (det, pasos) con notación clara tipo "hecho a mano".
    - Se elige la fila con más ceros para hacer la expansión (reduce trabajo y clarifica proceso).
    - Muestra matriz, línea de fórmula, cada término con signo, menor mostrado y cálculo recursivo.
    """
    indent = '    ' * depth
    n = len(matrix)
    if n == 0:
        return 1.0, [f"{indent}Matriz 0x0 -> det = 1"]
    if any(len(row) != n for row in matrix):
        raise ValueError("La matriz debe ser cuadrada.")
    # mostrar matriz actual
    header = [f"{indent}Matriz {n}x{n}:"]
    for line in matrix_to_str(matrix, fmt=nice_fraction):
        header.append(indent + "  " + line)
    # casos base
    if n == 1:
        val = float(matrix[0][0])
        lines = header + [f"{indent}Determinante de 1x1: det = {nice_fraction(val)}"]
        return val, lines
    if n == 2:
        a, b = matrix[0][0], matrix[0][1]
        c, d = matrix[1][0], matrix[1][1]
        det = float(a * d - b * c)
        lines = header + [
            f"{indent}Determinante de 2x2: det = a*d - b*c",
            f"{indent}  a = {nice_fraction(a)}, b = {nice_fraction(b)}, c = {nice_fraction(c)}, d = {nice_fraction(d)}",
            f"{indent}  det = ({nice_fraction(a)})*({nice_fraction(d)}) - ({nice_fraction(b)})*({nice_fraction(c)}) = {nice_fraction(det)}"
        ]
        return det, lines
    # elegir fila con más ceros (para expansion)
    zero_counts = [sum(1 for x in row if _is_zero(x)) for row in matrix]
    row_choice = max(range(n), key=lambda i: zero_counts[i])
    lines = header + [f"{indent}Elegimos expandir por la fila {row_choice} (con {zero_counts[row_choice]} ceros) para simplificar:"]
    lines.append(f"{indent}Fórmula: det = Σ_j (-1)^(i+j) * a[i][j] * det(M_ij)  (i = {row_choice})")
    det = 0.0
    term_strs = []
    for j in range(n):
        aij = matrix[row_choice][j]
        if _is_zero(aij):
            lines.append(f"{indent}  Término j={j}: a[{row_choice}][{j}] = {nice_fraction(aij)} -> cero, contribuye 0")
            continue
        # construir menor (eliminar fila row_choice y columna j)
        minor = [[matrix[r][c] for c in range(n) if c != j] for r in range(n) if r != row_choice]
        sign = (-1) ** (row_choice + j)
        det_minor, minor_steps = determinant_steps(minor, depth=depth+1)
        term = sign * aij * det_minor
        lines.append(f"{indent}  Término j={j}: a[{row_choice}][{j}] = {nice_fraction(aij)}, signo = (-1)^({row_choice}+{j}) = {sign}")
        lines.append(f"{indent}    det(M_{row_choice+1},{j+1}) = {nice_fraction(det_minor)}")
        lines.append(f"{indent}    Contribución = {nice_fraction(sign)} * ({nice_fraction(aij)}) * ({nice_fraction(det_minor)}) = {nice_fraction(term)}")
        # mostrar el menor (alineado)
        lines.append(f"{indent}    Menor M_{{{row_choice+1},{j+1}}}:")
        for l in matrix_to_str(minor, fmt=nice_fraction):
            lines.append(indent + "      " + l)
        # anexar pasos del menor con más sangría
        for s in minor_steps:
            lines.append(s)
        det += term
        term_strs.append(nice_fraction(term))
    # mostrar suma final explicitando los términos no nulos
    if term_strs:
        lines.append(f"{indent}Suma de contribuciones no nulas: det = " + " + ".join(term_strs) + f" = {nice_fraction(det)}")
    else:
        lines.append(f"{indent}Todos los términos fueron cero => det = 0")
    return float(det), lines

def determinant(matrix):
    det, _ = determinant_steps(matrix, depth=0)
    return det

# -------------------------
# LÓGICA: regla de Cramer (con pasos)
# -------------------------
def solve_cramer_steps(A, b, eps=1e-12):
    """
    Resuelve Ax=b usando la regla de Cramer y devuelve (solución, pasos) con notación clara 'a mano'.
    - Muestra Det(A) paso a paso.
    - Para cada variable muestra M_k (A con columna k reemplazada), su determinante con pasos,
      y el cálculo x_k = Det(M_k)/Det(A) tanto en fracción simplificada como decimal.
    """
    n = len(A)
    if any(len(row) != n for row in A) or len(b) != n:
        raise ValueError("Dimensiones inconsistentes.")
    steps = []
    steps.append("Cálculo de Det(A):")
    detA, detA_steps = determinant_steps(A, depth=0)
    steps.extend(detA_steps)
    steps.append(f"Resultado: Det(A) = {nice_fraction(detA)}")
    if abs(detA) < eps:
        raise ValueError("Determinante de A es cero (o muy cercano a cero). No se puede aplicar Cramer.")
    solution = []
    for col in range(n):
        # construir M sustituyendo la columna col por b
        M = [row[:] for row in A]
        for i in range(n):
            M[i][col] = b[i]
        steps.append("\n" + ("-"*60))
        steps.append(f"M_{col+1} = A con columna {col+1} reemplazada por b:")
        for line in matrix_to_str(M, fmt=nice_fraction):
            steps.append("  " + line)
        # calcular det(M)
        steps.append(f"Calcular Det(M_{col+1}):")
        detM, detM_steps = determinant_steps(M, depth=1)
        steps.extend(detM_steps)
        steps.append(f"Det(M_{col+1}) = {nice_fraction(detM)}")
        # mostrar división y fracción exacta si existe
        frac = None
        try:
            frac = Fraction( Fraction(detM).limit_denominator(), Fraction(detA).limit_denominator() ).limit_denominator()
            # crear fracción detM/detA exacta en términos de enteros si posible
            frac = Fraction(detM).limit_denominator() / Fraction(detA).limit_denominator()
            frac = frac.limit_denominator()
        except Exception:
            frac = None
        xi = detM / detA
        if frac is not None:
            steps.append(f"x{col+1} = Det(M_{col+1}) / Det(A) = {nice_fraction(detM)} / {nice_fraction(detA)} = {frac} = {nice_fraction(float(frac))}")
        else:
            steps.append(f"x{col+1} = Det(M_{col+1}) / Det(A) = {nice_fraction(detM)} / {nice_fraction(detA)} = {nice_fraction(xi)}")
        solution.append(xi)
    steps.append("\nSolución final (decimal):")
    for i, xi in enumerate(solution, start=1):
        steps.append(f"  x{i} = {nice_fraction(xi)}")
    return solution, steps

def solve_cramer(A, b, eps=1e-12):
    sol, _ = solve_cramer_steps(A, b, eps=eps)
    return sol

# -------------------------
# INTERFAZ TKINTER (todo en este archivo)
# -------------------------
class CramerApp(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=(12,12,12,12))
        self.root = root
        self.root.title("Regla de Cramer — Determinantes y Sistemas")
        self.style = ttk.Style(self.root)
        self._setup_style()
        self.grid(sticky=(N,S,E,W))
        self.n_var = IntVar(value=3)
        self.show_steps_var = IntVar(value=1)  # mostrar proceso por defecto
        self.entries_A = []  # matriz de Entry widgets
        self.entries_b = []  # vector independiente
        self._build_ui()
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

    def _setup_style(self):
        # Tema y fuentes
        try:
            self.style.theme_use('clam')
        except Exception:
            pass
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=10)
        self.style.configure("TFrame", background="#f6f8fb")
        self.style.configure("TLabel", background="#f6f8fb", font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))
        self.style.configure("TButton", padding=6)
        self.style.configure("Accent.TButton", background="#2e86de", foreground="white")
        self.style.map("Accent.TButton",
                       background=[('active', '#2164a8')])

    def _build_ui(self):
        header = ttk.Label(self, text="Regla de Cramer — Calculadora de Determinantes", style="Header.TLabel")
        header.grid(row=0, column=0, columnspan=4, sticky=W, pady=(0,8))

        # Controls: tamaño n
        controls = ttk.Frame(self)
        controls.grid(row=1, column=0, sticky=W)
        ttk.Label(controls, text="Orden n:").grid(row=0, column=0, sticky=W)
        spin = ttk.Spinbox(controls, from_=1, to=8, textvariable=self.n_var, width=4, command=self._rebuild_matrix)
        spin.grid(row=0, column=1, padx=(6,12))
        ttk.Button(controls, text="Reconstruir", command=self._rebuild_matrix).grid(row=0, column=2)
        # Mostrar pasos
        ttk.Checkbutton(controls, text="Mostrar proceso", variable=self.show_steps_var).grid(row=0, column=3, padx=(12,0))

        # Matriz y vector
        io_frame = ttk.Frame(self, padding=(6,6))
        io_frame.grid(row=2, column=0, sticky=(N,W,E))
        # Matrix A
        A_frame = ttk.LabelFrame(io_frame, text="Matriz A (coeficientes)", padding=(8,8))
        A_frame.grid(row=0, column=0, sticky=(N,W), padx=(0,12))
        self.A_frame = A_frame
        # Vector b
        b_frame = ttk.LabelFrame(io_frame, text="Vector b (independientes)", padding=(8,8))
        b_frame.grid(row=0, column=1, sticky=(N,W))
        self.b_frame = b_frame

        # Acciónes y resultados
        action_frame = ttk.Frame(self)
        action_frame.grid(row=3, column=0, sticky=(W,E), pady=(10,0))
        ttk.Button(action_frame, text="Calcular Determinante(A)", command=self._on_det).grid(row=0, column=0, padx=6)
        ttk.Button(action_frame, text="Calcular Determinante(Matriz seleccionada)", command=self._on_det_selected).grid(row=0, column=1, padx=6)
        ttk.Button(action_frame, text="Resolver (Regla de Cramer)", style="Accent.TButton", command=self._on_solve).grid(row=0, column=2, padx=6)

        # Output
        out_frame = ttk.LabelFrame(self, text="Resultados", padding=(8,8))
        out_frame.grid(row=4, column=0, sticky=(N,S,E,W), pady=(10,0))
        out_frame.columnconfigure(0, weight=1)
        self.output = ScrolledText(out_frame, height=16, wrap='word', font=("Consolas",10))
        self.output.grid(row=0, column=0, sticky=(N,S,E,W))
        # Inicializar matriz
        self._rebuild_matrix()

    def _clear_output(self):
        self.output.delete('1.0', 'end')

    def _write_output(self, text):
        self.output.insert('end', str(text) + "\n")

    def _rebuild_matrix(self):
        n = max(1, min(8, self.n_var.get()))
        self.n_var.set(n)
        # destruir widgets previos
        for widget in self.A_frame.winfo_children():
            widget.destroy()
        for widget in self.b_frame.winfo_children():
            widget.destroy()
        self.entries_A = []
        self.entries_b = []
        # construir grid A
        for i in range(n):
            row_entries = []
            for j in range(n):
                sv = StringVar(value="0")
                ent = ttk.Entry(self.A_frame, width=8, textvariable=sv, justify='center')
                ent.grid(row=i, column=j, padx=4, pady=4)
                row_entries.append(sv)
            self.entries_A.append(row_entries)
        # construir vector b
        for i in range(n):
            sv = StringVar(value="0")
            ent = ttk.Entry(self.b_frame, width=8, textvariable=sv, justify='center')
            ent.grid(row=i, column=0, padx=4, pady=4)
            self.entries_b.append(sv)
        # rellenar diagonal con 1 como ejemplo
        for i in range(n):
            for j in range(n):
                if i == j:
                    self.entries_A[i][j].set("1")
        self._clear_output()
        self._write_output(f"Matriz {n}x{n} generada. Edite los valores y presione Resolver o Calcular Determinante.")

    def _read_matrix(self):
        try:
            A = []
            for row in self.entries_A:
                Arow = [ to_float(sv.get()) for sv in row ]
                A.append(Arow)
            return A
        except ValueError as e:
            raise

    def _read_vector(self):
        try:
            b = [ to_float(sv.get()) for sv in self.entries_b ]
            return b
        except ValueError as e:
            raise

    def _on_det(self):
        try:
            A = self._read_matrix()
            self._clear_output()
            if self.show_steps_var.get():
                det, steps = determinant_steps(A, depth=0)
                self._write_output(f"Det(A) = {det:.8g}    (racional: {nice_fraction(det)})")
                self._write_output("Proceso (expansión por cofactores):")
                for line in steps:
                    self._write_output(line)
            else:
                det = determinant(A)
                self._write_output(f"Det(A) = {det:.8g}    (racional: {nice_fraction(det)})")
        except ValueError as e:
            messagebox.showerror("Error de entrada", str(e))

    def _on_det_selected(self):
        # Actualmente igual que _on_det; placeholder para seleccionar submatriz en UI.
        self._on_det()

    def _on_solve(self):
        try:
            A = self._read_matrix()
            b = self._read_vector()
            self._clear_output()
            if self.show_steps_var.get():
                self._write_output("Resolución por la regla de Cramer (paso a paso):")
                sol, steps = solve_cramer_steps(A, b)
                for line in steps:
                    self._write_output(line)
                self._write_output("\nSolución final:")
                for i, xi in enumerate(sol, start=1):
                    self._write_output(f" x{i} = {xi:.8g}    (racional: {nice_fraction(xi)})")
            else:
                self._write_output("Intentando resolver por la regla de Cramer...")
                detA = determinant(A)
                self._write_output(f"Det(A) = {detA:.8g}  —  {nice_fraction(detA)}")
                sol = solve_cramer(A, b)
                self._write_output("Solución (decimal):")
                for i, xi in enumerate(sol, start=1):
                    self._write_output(f" x{i} = {xi:.8g}    (racional: {nice_fraction(xi)})")
        except ValueError as e:
            messagebox.showerror("No se puede resolver", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))

def main():
    root = Tk()
    app = CramerApp(root)
    root.geometry("820x620")
    root.minsize(640, 480)
    root.mainloop()

if __name__ == "__main__":
    main()