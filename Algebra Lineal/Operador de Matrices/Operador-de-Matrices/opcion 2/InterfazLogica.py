import tkinter as tk
from tkinter import messagebox

# Colores y estilos
BG_COLOR = "#22223b"
FRAME_COLOR = "#4a4e69"
BTN_COLOR = "#9a8c98"
BTN_HOVER = "#c9ada7"
TEXT_COLOR = "#f2e9e4"
FONT_TITLE = ("Arial Rounded MT Bold", 22)
FONT_LABEL = ("Arial", 14)
FONT_BTN = ("Arial", 13, "bold")

class MatrizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Operador de Matrices Elegante")
        self.root.geometry("900x600")
        self.root.configure(bg=BG_COLOR)
        self.matrices = []
        self.n = 0

        self.menu_principal()

    def limpiar(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def menu_principal(self):
        self.limpiar()
        frame = tk.Frame(self.root, bg=FRAME_COLOR, bd=4, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=600, height=250)
        tk.Label(frame, text="¿Cuántas matrices\ndeseas crear?", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_TITLE).pack(pady=20)
        self.entrada_n = tk.Entry(frame, font=FONT_LABEL, justify="center")
        self.entrada_n.pack(pady=10)
        btn = tk.Button(frame, text="Crear", bg=BTN_COLOR, fg=BG_COLOR, font=FONT_BTN, command=self.crear_matrices, activebackground=BTN_HOVER)
        btn.pack(pady=20)
        self.add_hover(btn)

    def crear_matrices(self):
        try:
            self.n = int(self.entrada_n.get())
            if self.n <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Por favor, ingresa un número entero positivo.")
            return
        self.matrices = []
        self.crear_matriz(1)

    def crear_matriz(self, num):
        self.limpiar()
        frame = tk.Frame(self.root, bg=FRAME_COLOR, bd=4, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=450, height=320)
        tk.Label(frame, text=f"Creando matriz #{num}", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_TITLE).pack(pady=10)
        tk.Label(frame, text="Filas:", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_LABEL).pack()
        filas_entry = tk.Entry(frame, font=FONT_LABEL, justify="center")
        filas_entry.pack()
        tk.Label(frame, text="Columnas:", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_LABEL).pack()
        columnas_entry = tk.Entry(frame, font=FONT_LABEL, justify="center")
        columnas_entry.pack()
        def siguiente():
            try:
                filas = int(filas_entry.get())
                columnas = int(columnas_entry.get())
                if filas <= 0 or columnas <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Ingresa números enteros positivos.")
                return
            self.pedir_valores(num, filas, columnas)
        btn = tk.Button(frame, text="Siguiente", bg=BTN_COLOR, fg=BG_COLOR, font=FONT_BTN, command=siguiente, activebackground=BTN_HOVER)
        btn.pack(pady=20)
        self.add_hover(btn)

    def pedir_valores(self, num, filas, columnas):
        self.limpiar()
        frame = tk.Frame(self.root, bg=FRAME_COLOR, bd=4, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=650, height=350)
        tk.Label(frame, text=f"Introduce los valores de la matriz #{num}", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_TITLE).pack(pady=10)
        entries = []
        table_frame = tk.Frame(frame, bg=FRAME_COLOR)
        table_frame.pack()
        for i in range(filas):
            fila_entries = []
            for j in range(columnas):
                e = tk.Entry(table_frame, width=5, font=FONT_LABEL, justify="center")
                e.grid(row=i, column=j, padx=3, pady=3)
                fila_entries.append(e)
            entries.append(fila_entries)
        def guardar():
            matriz = []
            try:
                for i in range(filas):
                    fila = []
                    for j in range(columnas):
                        valor = float(entries[i][j].get())
                        fila.append(valor)
                    matriz.append(fila)
            except ValueError:
                messagebox.showerror("Error", "Todos los valores deben ser números.")
                return
            self.matrices.append(matriz)
            if num < self.n:
                self.crear_matriz(num+1)
            else:
                self.menu_operaciones()
        btn = tk.Button(frame, text="Guardar matriz", bg=BTN_COLOR, fg=BG_COLOR, font=FONT_BTN, command=guardar, activebackground=BTN_HOVER)
        btn.pack(pady=15)
        self.add_hover(btn)

    def menu_operaciones(self):
        self.limpiar()
        frame = tk.Frame(self.root, bg=FRAME_COLOR, bd=4, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=400, height=400)
        tk.Label(frame, text="Elige una operación:", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_TITLE).pack(pady=15)
        ops = [
            ("Sumar dos matrices", "suma"),
            ("Restar dos matrices", "resta"),
            ("Multiplicar dos matrices", "multiplicacion"),
            ("Dividir dos matrices", "division"),
            ("Mostrar matrices", "mostrar"),
            ("Salir", "salir")
        ]
        for texto, op in ops:
            btn = tk.Button(frame, text=texto, bg=BTN_COLOR, fg=BG_COLOR, font=FONT_BTN,
                            command=(self.menu_operaciones_accion(op)), activebackground=BTN_HOVER)
            btn.pack(fill=tk.X, pady=5, padx=30)
            self.add_hover(btn)

    def menu_operaciones_accion(self, op):
        def accion():
            if op == "mostrar":
                self.mostrar_todas()
            elif op == "salir":
                self.root.quit()
            else:
                self.elegir_matrices(op)
        return accion

    def elegir_matrices(self, operacion):
        self.limpiar()
        frame = tk.Frame(self.root, bg=FRAME_COLOR, bd=4, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=700, height=500)
        tk.Label(frame, text="Elige las matrices (por número):", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_TITLE).pack(pady=10)
        matrices_frame = tk.Frame(frame, bg=FRAME_COLOR)
        matrices_frame.pack()
        # Muestra máximo 3 matrices por fila
        for idx, matriz in enumerate(self.matrices):
            fila = idx // 3
            columna = idx % 3
            subframe = tk.Frame(matrices_frame, bg=FRAME_COLOR)
            subframe.grid(row=fila, column=columna, padx=10, pady=10)
            tk.Label(subframe, text=f"Matriz #{idx+1}", bg=FRAME_COLOR, fg=BTN_COLOR, font=FONT_LABEL).pack()
            self.mostrar_matriz(matriz, subframe)
        sel_frame = tk.Frame(frame, bg=FRAME_COLOR)
        sel_frame.pack(pady=15)
        tk.Label(sel_frame, text="Número de la primera matriz:", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_LABEL).grid(row=0, column=0, sticky="e")
        idx1_entry = tk.Entry(sel_frame, font=FONT_LABEL, width=5, justify="center")
        idx1_entry.grid(row=0, column=1, padx=10)
        tk.Label(sel_frame, text="Número de la segunda matriz:", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_LABEL).grid(row=1, column=0, sticky="e")
        idx2_entry = tk.Entry(sel_frame, font=FONT_LABEL, width=5, justify="center")
        idx2_entry.grid(row=1, column=1, padx=10)
        def operar():
            try:
                idx1 = int(idx1_entry.get().strip()) - 1
                idx2 = int(idx2_entry.get().strip()) - 1
                if idx1_entry.get().strip() == "" or idx2_entry.get().strip() == "":
                    raise ValueError
                if idx1 not in range(len(self.matrices)) or idx2 not in range(len(self.matrices)):
                    raise ValueError
            except Exception:
                messagebox.showerror("Error", "Elige números válidos de matriz.")
                return
            m1 = self.matrices[idx1]
            m2 = self.matrices[idx2]
            if operacion == "suma":
                if self.dimensiones_iguales(m1, m2):
                    resultado = self.suma_matrices(m1, m2)
                    self.mostrar_resultado(resultado, "Suma")
                else:
                    messagebox.showerror("Error", "Las matrices deben tener el mismo tamaño para sumar.")
            elif operacion == "resta":
                if self.dimensiones_iguales(m1, m2):
                    resultado = self.resta_matrices(m1, m2)
                    self.mostrar_resultado(resultado, "Resta")
                else:
                    messagebox.showerror("Error", "Las matrices deben tener el mismo tamaño para restar.")
            elif operacion == "multiplicacion":
                resultado = self.multiplicacion_matrices(m1, m2)
                if resultado is not None:
                    self.mostrar_resultado(resultado, "Multiplicación")
                else:
                    messagebox.showerror("Error", "Las columnas de la primera matriz deben ser igual a las filas de la segunda.")
            elif operacion == "division":
                if self.dimensiones_iguales(m1, m2):
                    resultado = self.division_matrices(m1, m2)
                    self.mostrar_resultado(resultado, "División (inf = división por cero)")
                else:
                    messagebox.showerror("Error", "Las matrices deben tener el mismo tamaño para dividir.")
        btn = tk.Button(frame, text="Realizar operación", bg=BTN_COLOR, fg=BG_COLOR, font=FONT_BTN, command=operar, activebackground=BTN_HOVER)
        btn.pack(pady=10)
        self.add_hover(btn)
        btn2 = tk.Button(frame, text="Volver al menú", bg=BTN_COLOR, fg=BG_COLOR, font=FONT_BTN, command=self.menu_operaciones, activebackground=BTN_HOVER)
        btn2.pack()
        self.add_hover(btn2)

    def mostrar_matriz(self, matriz, parent):
        # Crea un subframe solo para la tabla y usa grid ahí
        tabla = tk.Frame(parent, bg=FRAME_COLOR)
        tabla.pack()
        for i, fila in enumerate(matriz):
            for j, valor in enumerate(fila):
                l = tk.Label(tabla, text=f"{valor:.2f}", bg=TEXT_COLOR, fg=BG_COLOR, borderwidth=1, relief="solid", width=8, font=FONT_LABEL)
                l.grid(row=i, column=j, padx=1, pady=1)

    def mostrar_resultado(self, matriz, titulo):
        ventana = tk.Toplevel(self.root)
        ventana.title(titulo)
        ventana.configure(bg=BG_COLOR)
        frame = tk.Frame(ventana, bg=FRAME_COLOR, bd=4, relief="ridge")
        frame.pack(padx=30, pady=30)
        tk.Label(frame, text=titulo, bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_TITLE).pack(pady=10)
        tabla = tk.Frame(frame, bg=FRAME_COLOR)
        tabla.pack()
        for i, fila in enumerate(matriz):
            for j, valor in enumerate(fila):
                l = tk.Label(tabla, text=f"{valor:.2f}", bg=TEXT_COLOR, fg=BG_COLOR, borderwidth=1, relief="solid", width=8, font=FONT_LABEL)
                l.grid(row=i, column=j, padx=1, pady=1)

    def mostrar_todas(self):
        self.limpiar()
        frame = tk.Frame(self.root, bg=FRAME_COLOR, bd=4, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=800, height=500)
        tk.Label(frame, text="Todas las matrices:", bg=FRAME_COLOR, fg=TEXT_COLOR, font=FONT_TITLE).pack(pady=10)
        matrices_frame = tk.Frame(frame, bg=FRAME_COLOR)
        matrices_frame.pack()
        # Muestra máximo 3 matrices por fila
        for idx, matriz in enumerate(self.matrices):
            fila = idx // 3
            columna = idx % 3
            subframe = tk.Frame(matrices_frame, bg=FRAME_COLOR)
            subframe.grid(row=fila, column=columna, padx=10, pady=10)
            tk.Label(subframe, text=f"Matriz #{idx+1}", bg=FRAME_COLOR, fg=BTN_COLOR, font=FONT_LABEL).pack()
            self.mostrar_matriz(matriz, subframe)
        btn = tk.Button(frame, text="Volver al menú", bg=BTN_COLOR, fg=BG_COLOR, font=FONT_BTN, command=self.menu_operaciones, activebackground=BTN_HOVER)
        btn.pack(pady=20)
        self.add_hover(btn)

    # Funciones de operaciones y validaciones
    def dimensiones_iguales(self, m1, m2):
        return len(m1) == len(m2) and all(len(f1) == len(f2) for f1, f2 in zip(m1, m2))

    def suma_matrices(self, m1, m2):
        return [[m1[i][j] + m2[i][j] for j in range(len(m1[0]))] for i in range(len(m1))]

    def resta_matrices(self, m1, m2):
        return [[m1[i][j] - m2[i][j] for j in range(len(m1[0]))] for i in range(len(m1))]

    def multiplicacion_matrices(self, m1, m2):
        filas_m1 = len(m1)
        columnas_m1 = len(m1[0])
        filas_m2 = len(m2)
        columnas_m2 = len(m2[0])
        if columnas_m1 != filas_m2:
            return None
        resultado = []
        for i in range(filas_m1):
            fila = []
            for j in range(columnas_m2):
                suma = 0
                for k in range(columnas_m1):
                    suma += m1[i][k] * m2[k][j]
                fila.append(suma)
            resultado.append(fila)
        return resultado

    def division_matrices(self, m1, m2):
        resultado = []
        for i in range(len(m1)):
            fila = []
            for j in range(len(m1[0])):
                if m2[i][j] == 0:
                    fila.append(float('inf'))
                else:
                    fila.append(m1[i][j] / m2[i][j])
            resultado.append(fila)
        return resultado

    def add_hover(self, button):
        # Cambia el color del botón cuando el mouse pasa por encima
        def on_enter(e):
            button['background'] = BTN_HOVER
        def on_leave(e):
            button['background'] = BTN_COLOR
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

if __name__ == "__main__":
    root = tk.Tk()
    app = MatrizApp(root)
    root.mainloop()