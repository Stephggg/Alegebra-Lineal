"""
independenciaLineal.py

Programa para determinar si un conjunto de vectores es linealmente independiente.

Funciones principales (nombres en español):
 - rango(matriz): calcula el rango de una matriz usando eliminación gaussiana (filas).
 - es_independiente(vectores): devuelve True si los vectores (cada uno como lista/tupla)
	 son linealmente independientes.

Incluye ejemplos y un pequeño runner que muestra casos independientes y dependientes.
"""

from typing import List
import sys
from fractions import Fraction
import math


def rango(matriz: List[List[float]], tol: float = 1e-12) -> int:
	"""Calcula el rango de la matriz (lista de filas) usando eliminación por filas.

	La matriz se trabaja en copia y se asume que cada fila es una lista de números (floats).
	Devuelve el número de pivotes (rango).
	"""
	# Copiar y convertir a float
	A = [list(map(float, row)) for row in matriz]
	m = len(A)
	if m == 0:
		return 0
	n = len(A[0])
	r = 0  # fila actual para pivote
	for c in range(n):
		# Buscar pivote en columna c a partir de la fila r
		pivot_row = None
		max_val = 0.0
		for i in range(r, m):
			val = abs(A[i][c])
			if val > max_val:
				max_val = val
				pivot_row = i
		if pivot_row is None or max_val <= tol:
			continue
		# Intercambiar filas r y pivot_row
		if pivot_row != r:
			A[r], A[pivot_row] = A[pivot_row], A[r]
		# Normalizar fila r
		pivot = A[r][c]
		A[r] = [x / pivot for x in A[r]]
		# Eliminar en otras filas
		for i in range(m):
			if i != r:
				factor = A[i][c]
				if abs(factor) > tol:
					A[i] = [a_i - factor * a_r for a_i, a_r in zip(A[i], A[r])]
		r += 1
		if r == m:
			break
	return r


def es_independiente(vectores: List[List[float]], tol: float = 1e-12) -> bool:
	"""Determina si el conjunto de vectores es linealmente independiente.

	vectores: lista de vectores, cada vector es una lista o tupla (componentes).
	Un conjunto de m vectores en R^n es independiente si el rango de la matriz
	n x m (cada vector como columna) es igual a m.
	"""
	if not vectores:
		# El conjunto vacío se considera linealmente independiente por convención
		return True
	# Verificar dimensiones
	m = len(vectores)
	n = len(vectores[0])
	for v in vectores:
		if len(v) != n:
			raise ValueError("Todos los vectores deben tener la misma dimensión")
	# Construir la matriz como lista de filas (n filas, m columnas)
	# matrix_rows[i][j] = vectores[j][i]
	matrix_filas = [[float(v[j]) for v in vectores] for j in range(n)]
	r = rango(matrix_filas, tol=tol)
	return r == m


def rref(matrix: List[List[float]], tol: float = 1e-12):
	"""Devuelve la forma escalonada reducida por filas (RREF) de la matriz y la lista de columnas pivote.

	matrix: lista de filas (muestras) con números.
	Retorna (R, pivots) donde R es la matriz en RREF y pivots es la lista de índices de columnas pivote.
	"""
	# Trabajar sobre copia
	A = [list(map(float, row)) for row in matrix]
	rows = len(A)
	cols = len(A[0]) if rows > 0 else 0
	r = 0
	pivots = []
	for c in range(cols):
		# buscar pivot
		pivot_row = None
		max_val = 0.0
		for i in range(r, rows):
			if abs(A[i][c]) > max_val:
				max_val = abs(A[i][c])
				pivot_row = i
		if pivot_row is None or max_val <= tol:
			continue
		# swap
		A[r], A[pivot_row] = A[pivot_row], A[r]
		# normalize
		piv = A[r][c]
		A[r] = [x / piv for x in A[r]]
		# eliminate other rows
		for i in range(rows):
			if i != r:
				factor = A[i][c]
				if abs(factor) > tol:
					A[i] = [a_i - factor * a_r for a_i, a_r in zip(A[i], A[r])]
		pivots.append(c)
		r += 1
		if r == rows:
			break
	# cleanup small values
	for i in range(rows):
		for j in range(cols):
			if abs(A[i][j]) <= tol:
				A[i][j] = 0.0
	return A, pivots


def obtener_relacion_dependencia(vectores: List[List[float]], tol: float = 1e-12):
	"""Si los vectores son dependientes, devuelve un vector de coeficientes no nulos c (long m)
	tal que sum_j c_j * v_j = 0. Si son independientes, devuelve None.

	Estrategia: construir la matriz n x m (filas = componentes), obtener RREF y pivotes.
	Las columnas que no son pivote son variables libres; fijar una libre a 1 y calcular las pivotes.
	Devuelve la primera relación encontrada.
	"""
	if not vectores:
		return None
	m = len(vectores)
	n = len(vectores[0])
	# construir matriz A de tamaño n x m
	A = [[float(v[j]) for v in vectores] for j in range(n)]
	R, pivots = rref(A, tol=tol)
	rankA = len(pivots)
	if rankA == m:
		return None
	# identificar columnas libres
	all_cols = list(range(m))
	piv_set = set(pivots)
	free_cols = [c for c in all_cols if c not in piv_set]
	if not free_cols:
		return None
	# tomamos la primera libre y asignamos 1 a esa variable
	free = free_cols[0]
	# Construir vector c de longitud m
	c = [0.0] * m
	c[free] = 1.0
	# Para cada pivot, la ecuación en RREF indica el valor del pivot en términos de libres
	# R es n x m; sin embargo, pivots corresponden a columnas con 1 en alguna fila
	# Para cada pivot column p, encontrar la fila r donde R[r][p] == 1
	rows = len(R)
	cols = len(R[0]) if rows > 0 else 0
	pivot_row_for_col = {}
	for i in range(rows):
		for j in range(cols):
			if abs(R[i][j] - 1.0) < tol:
				pivot_row_for_col[j] = i
				break
	for p in pivots:
		row = pivot_row_for_col.get(p, None)
		if row is None:
			continue
		# pivot variable x_p = - sum_{free cols} R[row][free] * x_free
		s = 0.0
		for f in free_cols:
			s += R[row][f] * c[f]
		c[p] = -s
	# Normalizar (opcional): devolver coeficientes con entero si es posible
	return c


def normalizar_a_enteros(coefs: List[float], tol: float = 1e-12):
	"""Normaliza una lista de coeficientes reales a enteros reducidos (sin denominadores comunes).

	Ejemplo: [0.5, -1.0] -> [1, -2]
	Devuelve None si todos los coeficientes son (casi) cero.
	"""
	if not coefs:
		return None
	# eliminar ceros muy pequeños
	c = [0.0 if abs(x) <= tol else float(x) for x in coefs]
	if all(abs(x) == 0.0 for x in c):
		return None
	# convertir a fracciones y limitar denominador para evitar longitudes enormes
	fracs = [Fraction(x).limit_denominator(1000000) for x in c]
	# calcular lcm de denominadores
	dens = [f.denominator for f in fracs]
	lcm = 1
	for d in dens:
		lcm = lcm * d // math.gcd(lcm, d)
	ints = [int(f.numerator * (lcm // f.denominator)) for f in fracs]
	# simplificar por gcd
	g = 0
	for v in ints:
		g = math.gcd(g, abs(v))
	if g == 0:
		return ints
	ints = [v // g for v in ints]
	# asegurar signo consistente: preferir primer no-cero positivo
	for v in ints:
		if v != 0:
			if v < 0:
				ints = [-x for x in ints]
			break
	return ints


def imprimir_resultado(vectores: List[List[float]]):
	try:
		indep = es_independiente(vectores)
		print("Vectores:")
		for v in vectores:
			print(f"  {v}")
		print("-> Linealmente independientes" if indep else "-> Linealmente dependientes")
	except Exception as e:
		print("Error al evaluar vectores:", e)


def ejemplos():
	# Ejemplo 1: base canónica en R^3 (independientes)
	e1 = [1, 0, 0]
	e2 = [0, 1, 0]
	e3 = [0, 0, 1]

	# Ejemplo 2: vectores dependientes (v2 = 2*v1)
	v1 = [1, 2, 3]
	v2 = [2, 4, 6]

	# Ejemplo 3: más vectores que dimensión -> dependientes
	a = [1, 0]
	b = [0, 1]
	c = [1, 1]

	print("--- Ejemplos rápidos ---")
	imprimir_resultado([e1, e2, e3])
	print()
	imprimir_resultado([v1, v2])
	print()
	imprimir_resultado([a, b, c])


def main(argv=None):
	argv = argv if argv is not None else sys.argv[1:]
	if argv and argv[0] in ("-h", "--help"):
		print("Uso: ejecutar el script. Por defecto muestra ejemplos. Para probar vectores propios, editar el bloque de ejemplos o importar las funciones.")
		return
	ejemplos()


if __name__ == "__main__":
	main()

