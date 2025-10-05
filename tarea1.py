#!/usr/bin/env python3
import sys

FILAS = 6
COLUMNAS = 6
TAM_TOTAL = FILAS * COLUMNAS

def obtener_posiciones(cadena):

    # QUE: Devuelve un diccionario con las posiciones (fila,columna) de cada vehículo.
    # POR QUE: Facilita acceder a las coordenadas de cada vehículo para verificar el nivel y responder a preguntas del juego.

    posiciones = {}
    for i, c in enumerate(cadena):
        if c != 'o':
            fila, col = divmod(i, COLUMNAS)
            posiciones.setdefault(c, []).append((fila, col))
    return posiciones

def verificar_nivel(cadena):
   
    # QUE: Verifica que un nivel de Rush Hour es válido según las reglas del juego.
    # POR QUE: Garantiza que la cadena del nivel cumple con las restricciones necesarias antes de intentar resolver o analizar el tablero.
 
    # 1. Comprobar tamaño
    if len(cadena) != TAM_TOTAL:
        return 1

    # 2. Comprobar caracteres válidos
    if any(not (c == 'o' or ('A' <= c <= 'Z')) for c in cadena):
        return 2

    # 3. Comprobar si existe coche rojo 'A'
    if 'A' not in cadena:
        return 3

    posiciones = obtener_posiciones(cadena)
    posA = posiciones['A']

    # 4. Comprobar que el coche rojo está en la fila de salida (fila 2 → índice 2)
    if not all(f == 2 for f, _ in posA):
        return 4

    # 5. Comprobar que está en horizontal
    if len(set(f for f, _ in posA)) > 1:
        return 5

    # 6 y 7. Comprobar longitudes válidas y contigüidad
    for vehiculo, coords in posiciones.items():
        filas = set(f for f, _ in coords)
        columnas = set(c for _, c in coords)

        # Determinar orientación
        es_horizontal = len(filas) == 1
        es_vertical = len(columnas) == 1

        # 7. No horizontal ni vertical (Inclinado o disperso)
        if not (es_horizontal or es_vertical):
            return 7
        
        # Calcular la longitud (rango)
        if es_horizontal:
            longitud_rango = max(columnas) - min(columnas) + 1
        else: # es_vertical
            longitud_rango = max(filas) - min(filas) + 1

        # 6. Comprobar longitud válida (2 o 3)
        if longitud_rango < 2 or longitud_rango > 3:
            return 6

        # 7. Comprobar Contigüidad (Si el rango total es igual al número de piezas)
        # Esto detecta vehículos separados (Ej: B o B)
        if longitud_rango != len(coords):
            return 7

    return 0

# Funciones para 'question'
def donde_esta(cadena, vehiculo):
    
    # QUE: Devuelve la lista de posiciones (fila,columna) de un vehículo.
    # POR QUE: Permite conocer la ubicación exacta de cualquier vehículo en el tablero.

    posiciones = obtener_posiciones(cadena)
    if vehiculo not in posiciones:
        return "Vehículo no encontrado"
    # Mantener índices 0-based según los ejemplos de clase
    return "".join(f"({f},{c})" for f, c in posiciones[vehiculo])
 
def tamaño_vehiculo(cadena, vehiculo):
    
    #QUE: Devuelve la longitud de un vehículo (2 o 3).
    #POR QUE: Permite saber el tamaño de un vehículo para validar movimientos y verificar el nivel.
    
    posiciones = obtener_posiciones(cadena)
    if vehiculo not in posiciones:
        return "Vehículo no encontrado"
    coords = posiciones[vehiculo]
    filas = set(f for f, _ in coords)
    columnas = set(c for _, c in coords)
    if len(filas) == 1:  # horizontal
        return max(columnas) - min(columnas) + 1
    else:  # vertical
        return max(filas) - min(filas) + 1

def que_hay(cadena, fila, columna):
    
    # QUE: Devuelve el contenido de la celda especificada (vehículo o 'o').
    # POR QUE: Permite consultar qué hay en cualquier celda del tablero para análisis o visualización.
    
    if not (0 <= fila < FILAS and 0 <= columna < COLUMNAS):
        return "Coordenadas fuera de rango"
    return cadena[fila * COLUMNAS + columna]

def cuantos_vehiculos(cadena):
    
    #QUE: Devuelve el número de vehículos distintos en el tablero.
    #POR QUE: Permite conocer la cantidad de vehículos presentes en un nivel.
    
    posiciones = obtener_posiciones(cadena)
    return len(posiciones)

def accion_question(cadena, parametros):
    
    # QUE: Procesa la acción 'question' según los parámetros dados.
    # POR QUE: Centraliza todas las preguntas posibles sobre el nivel para simplificar el main.

    if "--whereis" in parametros:
        idx = parametros.index("--whereis") + 1
        vehiculo = parametros[idx]
        print(donde_esta(cadena, vehiculo))
    elif "--size" in parametros:
        idx = parametros.index("--size") + 1
        vehiculo = parametros[idx]
        print(tamaño_vehiculo(cadena, vehiculo))
    elif "--what" in parametros:
        idx = parametros.index("--what") + 1
        f, c = map(int, parametros[idx].split(","))
        print(que_hay(cadena, f, c))
    elif "--howmany" in parametros:
        print(cuantos_vehiculos(cadena))
    else:
        print("Parámetros de question no válidos")

def main():
    
    # QUE: Función principal que procesa los argumentos de línea de comandos y ejecuta la acción solicitada (verify o question).
    # POR QUE: Permite invocar el programa desde la terminal con la sintaxis esperada y manejar diferentes acciones de forma unificada.
    
    if len(sys.argv) < 4:
        print("Uso: python3 rushhour.py <acción> -s <cadena> [opciones]")
        sys.exit(1)

    accion = sys.argv[1]
    if "-s" not in sys.argv:
        print("Falta el parámetro -s")
        sys.exit(1)

    cadena = sys.argv[sys.argv.index("-s") + 1]

    if accion == "verify":
        print(verificar_nivel(cadena))
    elif accion == "question":
        parametros = sys.argv[sys.argv.index("-s") + 2:]
        accion_question(cadena, parametros)
    else:
        print("Acción no reconocida")

if __name__ == "__main__":
    main()
