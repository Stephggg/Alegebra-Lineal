def dimensiones_iguales(m1, m2):
    return len(m1) == len(m2) and all(len(f1) == len(f2) for f1, f2 in zip(m1, m2))

def suma_matrices(m1, m2):
    return [[m1[i][j] + m2[i][j] for j in range(len(m1[0]))] for i in range(len(m1))]

def resta_matrices(m1, m2):
    return [[m1[i][j] - m2[i][j] for j in range(len(m1[0]))] for i in range(len(m1))]

def multiplicacion_matrices(m1, m2):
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

def division_matrices(m1, m2):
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