# Esta función sirve para crear una matriz (como una tabla de números)
def crear_matriz():
    while True:
        try:
            # Pedimos cuántas filas y columnas tendrá la matriz
            filas = int(input("Número de filas: "))
            columnas = int(input("Número de columnas: "))
            # Si el número es menor o igual a cero, pedimos de nuevo
            if filas <= 0 or columnas <= 0:
                print("Las filas y columnas deben ser mayores que cero.")
                continue
            break
        except ValueError:
            # Si escriben algo que no es número, mostramos un mensaje
            print("Por favor, ingresa un número entero válido.")
    matriz = []
    print("Introduce los elementos fila por fila:")
    # Ahora pedimos cada número de la matriz, uno por uno
    for i in range(filas):
        fila = []
        for j in range(columnas):
            while True:
                try:
                    valor = float(input(f"Elemento [{i+1}][{j+1}]: "))
                    break
                except ValueError:
                    print("Por favor, ingresa un número válido.")
            fila.append(valor)
        matriz.append(fila)
    return matriz

# Esta función muestra la matriz en la pantalla
def mostrar_matriz(matriz):
    for fila in matriz:
        # Mostramos cada número con dos decimales
        print(" ".join(f"{elem:.2f}" for elem in fila))

# Esta función revisa si dos matrices tienen el mismo tamaño
def dimensiones_iguales(m1, m2):
    return len(m1) == len(m2) and all(len(f1) == len(f2) for f1, f2 in zip(m1, m2))
    #zip es una función que "empareja" elementos de dos listas para compararlos.

# Esta función suma dos matrices
def suma_matrices(m1, m2):
    return [[m1[i][j] + m2[i][j] for j in range(len(m1[0]))] for i in range(len(m1))]
    # esto significa: para cada fila i y cada columna j, suma los elementos correspondientes de m1 y m2

# Esta función resta dos matrices
def resta_matrices(m1, m2):
    return [[m1[i][j] - m2[i][j] for j in range(len(m1[0]))] for i in range(len(m1))]
    # esto significa: para cada fila i y cada columna j, resta los elementos correspondientes de m1 y m2

# Esta función multiplica dos matrices (como en la escuela)
def multiplicacion_matrices(m1, m2):
    filas_m1 = len(m1)
    columnas_m1 = len(m1[0])
    filas_m2 = len(m2)
    columnas_m2 = len(m2[0])
    # Para multiplicar, las columnas de la primera deben ser igual a las filas de la segunda
    if columnas_m1 != filas_m2:
        return None
    resultado = []
    for i in range(filas_m1):
        fila = []
        for j in range(columnas_m2):
            suma = 0
            for k in range(columnas_m1):
                suma += m1[i][k] * m2[k][j]
                # significa: multiplica el elemento de la fila i y columna k de m1
                # por el elemento de la fila k y columna j de m2, y suma todo
            fila.append(suma)
        resultado.append(fila)
    return resultado

# Esta función divide dos matrices, número por número
def division_matrices(m1, m2):
    resultado = []
    for i in range(len(m1)):
        fila = []
        for j in range(len(m1[0])):
            if m2[i][j] == 0:
                fila.append(float('inf'))  # Si hay un cero, ponemos "infinito"
            else:
                fila.append(m1[i][j] / m2[i][j])
        resultado.append(fila)
    return resultado

# Aquí empieza el programa principal
def main():
    matrices = []
    # Primero preguntamos cuántas matrices quiere crear el usuario
    while True:
        try:
            n = int(input("¿Cuántas matrices deseas crear? "))
            if n <= 0:
                print("Debes crear al menos una matriz.")
                continue
            break
        except ValueError:
            print("Por favor, ingresa un número entero válido.")
    # Creamos cada matriz y la guardamos en una lista
    for i in range(n):
        print(f"\nCreando matriz #{i+1}:")
        matriz = crear_matriz()
        matrices.append(matriz)
    
    # Ahora mostramos el menú de operaciones
    while True:
        print("\nOperaciones disponibles:")
        print("1. Sumar dos matrices")
        print("2. Restar dos matrices")
        print("3. Multiplicar dos matrices")
        print("4. Dividir dos matrices (elemento a elemento)")
        print("5. Mostrar matrices")
        print("6. Salir")
        opcion = input("Elige una opción: ")
        
        if opcion == '6':
            print("¡Hasta luego!")
            break
        elif opcion in ['1', '2', '3', '4']:
            # Mostramos todas las matrices para que el usuario elija
            print("\nEstas son las matrices disponibles:")
            for idx, matriz in enumerate(matrices):
                print(f"Matriz #{idx+1}:")
                mostrar_matriz(matriz)
                print()
            # Pedimos al usuario que elija con cuáles matrices quiere operar
            while True:
                try:
                    idx1 = int(input("¿Con qué matriz quieres operar primero? (escribe el número correspondiente): ")) - 1
                    idx2 = int(input("¿Con qué otra matriz quieres operar? (escribe el número correspondiente): ")) - 1
                    if idx1 not in range(n) or idx2 not in range(n):
                        print("Índices inválidos. Intenta de nuevo.")
                        continue
                    break
                except ValueError:
                    print("Por favor, ingresa un número entero válido.")
            m1, m2 = matrices[idx1], matrices[idx2]
            # Dependiendo de la opción, hacemos la operación
            if opcion == '1':
                if dimensiones_iguales(m1, m2):
                    resultado = suma_matrices(m1, m2)
                    print("Resultado de la suma:")
                    mostrar_matriz(resultado)
                else:
                    print("Error: Las matrices deben tener las mismas dimensiones para sumar.")
            elif opcion == '2':
                if dimensiones_iguales(m1, m2):
                    resultado = resta_matrices(m1, m2)
                    print("Resultado de la resta:")
                    mostrar_matriz(resultado)
                else:
                    print("Error: Las matrices deben tener las mismas dimensiones para restar.")
            elif opcion == '3':
                resultado = multiplicacion_matrices(m1, m2)
                if resultado is not None:
                    print("Resultado de la multiplicación:")
                    mostrar_matriz(resultado)
                else:
                    print("Error: El número de columnas de la primera matriz debe ser igual al número de filas de la segunda.")
            elif opcion == '4':
                if dimensiones_iguales(m1, m2):
                    resultado = division_matrices(m1, m2)
                    print("Resultado de la división elemento a elemento (inf = división por cero):")
                    mostrar_matriz(resultado)
                else:
                    print("Error: Las matrices deben tener las mismas dimensiones para dividir.")
        elif opcion == '5':
            # Si elige mostrar matrices, las mostramos todas
            for idx, matriz in enumerate(matrices):
                print(f"\nMatriz #{idx+1}:")
                mostrar_matriz(matriz)
        else:
            # Si elige una opción que no existe, mostramos un mensaje
            print("Opción inválida. Por favor, elige una opción del 1 al 6.")

# Esto hace que el programa empiece cuando lo ejecutamos
if __name__ == "__main__":
    main()