def imprimir_matriz(matriz):
    for fila in matriz:
        print("  ".join(f"{num:8.4f}" for num in fila))
    print()

def gauss_jordan(matriz):
    n = len(matriz)
    m = len(matriz[0])

    print("Matriz aumentada inicial:")
    imprimir_matriz(matriz)

    for i in range(n):
        # Hacemos que el elemento diagonal sea 1
        pivote = matriz[i][i]
        if pivote == 0:
            # Buscar una fila abajo para intercambiar
            for k in range(i+1, n):
                if matriz[k][i] != 0:
                    matriz[i], matriz[k] = matriz[k], matriz[i]
                    print(f"Intercambio de fila {i+1} con fila {k+1}:")
                    imprimir_matriz(matriz)
                    pivote = matriz[i][i]
                    break
            else:
                print("No se puede resolver: sistema sin solución única.")
                return None

        for j in range(i, m):
            matriz[i][j] /= pivote
        print(f"Fila {i+1} dividida por el pivote {pivote:.4f}:")
        imprimir_matriz(matriz)

        # Hacemos ceros en la columna i para todas las filas menos la i
        for k in range(n):
            if k != i:
                factor = matriz[k][i]
                for j in range(i, m):
                    matriz[k][j] -= factor * matriz[i][j]
                print(f"Fila {k+1} menos {factor:.4f} * fila {i+1}:")
                imprimir_matriz(matriz)

    # Solución
    solucion = [matriz[i][-1] for i in range(n)]
    print("Solución encontrada:")
    for idx, val in enumerate(solucion):
        print(f"x{idx+1} = {val:.4f}")
    return solucion

def main():
    print("Sistema de ecuaciones lineales por Gauss-Jordan")
    n = int(input("¿Cuántas variables? "))
    matriz = []
    for i in range(n):
        fila = []
        print(f"\nEcuación {i+1}:")
        for j in range(n):
            coef = float(input(f"Coeficiente de x{j+1}: "))
            fila.append(coef)
        b = float(input("Término independiente: "))
        fila.append(b)
        matriz.append(fila)

    gauss_jordan(matriz)

if __name__ == "__main__":
    main()