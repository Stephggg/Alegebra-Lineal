import sys
import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation,
)
import plotly.graph_objects as go

import tempfile
import os
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QLabel, QPushButton, QMessageBox
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import QUrl



class Graficador(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Graficador Interactivo - tipo Desmos (Local)")
        self.setGeometry(100, 100, 1000, 700)

        layout = QVBoxLayout()
        control_layout = QHBoxLayout()

        self.label = QLabel("f(x) =")
        self.label.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.input = QLineEdit("")  # sin ecuación por defecto
        self.input.setPlaceholderText("Ej: sin(x) + 0.2*x**2")
        self.input.setStyleSheet("font-size: 16px; padding: 4px;")

        self.btn = QPushButton("Graficar")
        self.btn.setStyleSheet("font-size: 16px; padding: 6px;")
        self.btn.clicked.connect(self.graficar)

        control_layout.addWidget(self.label)
        control_layout.addWidget(self.input)
        control_layout.addWidget(self.btn)

        layout.addLayout(control_layout)

        # Navegador embebido para mostrar la gráfica interactiva
        self.web = QWebEngineView()
        layout.addWidget(self.web)

        self.setLayout(layout)

        # Archivo temporal HTML
        self.temp_html = os.path.join(tempfile.gettempdir(), "grafica_interactiva.html")

        # No graficar por defecto: esperar a que el usuario pulse "Graficar"

    def graficar(self):
        expr_text = self.input.text().strip()
        if not expr_text:
            QMessageBox.information(self, "Información", "Ingrese una expresión en el campo f(x).")
            return
        # Normalizaciones: permitir ^ como potencia y notación más humana
        expr_text = expr_text.replace("·", "*")  # por si hay multiplicación centrada
        expr_text = expr_text.replace("^", "**")  # asegurar potencia en entradas tipo e^x
        # Transformaciones para parsear notación humana (2x, ^, funciones, etc.)
        transformations = (
            standard_transformations
            + (implicit_multiplication_application,)
            + (convert_xor,)
            + (function_exponentiation,)
        )
        # Alias y constantes comunes
        local_dict = {
            "e": sp.E,
            "E": sp.E,
            "pi": sp.pi,
            "PI": sp.pi,
            "ln": sp.log,
            "log": sp.log,
            "sqrt": sp.sqrt,
            "exp": sp.exp,
            "sin": sp.sin,
            "cos": sp.cos,
            "tan": sp.tan,
            "asin": sp.asin,
            "acos": sp.acos,
            "atan": sp.atan,
            "sinh": sp.sinh,
            "cosh": sp.cosh,
            "tanh": sp.tanh,
            # identidades expresadas como expresiones sympy
            "sec": lambda x: 1 / sp.cos(x),
            "csc": lambda x: 1 / sp.sin(x),
            "cot": lambda x: sp.cos(x) / sp.sin(x),
        }
        x = sp.Symbol("x")

        try:
            expr = parse_expr(expr_text, local_dict=local_dict, transformations=transformations, evaluate=True)
            f = sp.lambdify(x, expr, modules=["numpy"])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Expresión inválida:\n{e}")
            return

        xs = np.linspace(-10, 10, 1500)
        try:
            ys = f(xs)
            ys = np.real_if_close(ys)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo evaluar la función:\n{e}")
            return

        # Renderizado LaTeX para título
        latex_expr = sp.latex(expr)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines",
            name="",               # sin nombre en la leyenda
            showlegend=False,      # oculta la leyenda
            hovertemplate='%{x}<br>%{y}<extra></extra>'  # quita el nombre del hover
        ))
        fig.update_layout(
            title="",                 # sin visualización de la función renderizada
            xaxis_title="x",
            yaxis_title="f(x)",
            template="plotly_white",
            hovermode="x unified",
            width=950,
            height=600,
        )
        fig.update_xaxes(showgrid=True, zeroline=True)
        fig.update_yaxes(showgrid=True, zeroline=True)

        # Guardar HTML temporal y mostrarlo en el visor
        fig.write_html(self.temp_html, include_mathjax=False, auto_open=False)
        self.web.setUrl(QUrl.fromLocalFile(self.temp_html))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Graficador()
    window.show()
    sys.exit(app.exec())
