#!/usr/bin/env python3
from consultas import obtener_posiciones

FILAS = 6
COLUMNAS = 6

def es_objetivo(cadena):
    # QUE: Comprueba si el nivel representado por la cadena está en estado objetivo (resuelto).
    # POR QUE: Permite determinar si el jugador ha alcanzado la meta del juego.
    # Devuelve True si el coche 'A' ocupa la casilla de salida (2,5).
    
    posiciones = obtener_posiciones(cadena)
    if 'A' not in posiciones:
        return False
    return any(f == 2 and c == 5 for f, c in posiciones['A'])

# Implementa la función sucesores para el problema Rush Hour.
# Representa el estado como una cadena de 36 caracteres (tablero 6x6).
def generar_sucesores(cadena):

    # QUE: Genera todos los estados sucesores posibles desde el estado actual del tablero.
    # POR QUE: Es fundamental para explorar el espacio de estados en algoritmos de búsqueda para

    tablero = [list(cadena[i*6:(i+1)*6]) for i in range(6)]
    vehiculos = {}

    # 1 Identificar vehículos y sus posiciones
    for fila in range(6):
        for col in range(6):
            c = tablero[fila][col]
            if c != 'o':
                vehiculos.setdefault(c, []).append((fila, col))

    sucesores = []

    # 2 Para cada vehículo (en orden alfabético)
    for v in sorted(vehiculos.keys()):
        posiciones = sorted(vehiculos[v])
        inicio = posiciones[0]
        fin = posiciones[-1]

        # Detectar orientación
        if inicio[0] == fin[0]:
            orientacion = 'H'  # horizontal
        else:
            orientacion = 'V'  # vertical

        # 3Calcular movimientos posibles
        if orientacion == 'H':
            fila = inicio[0]

            # Mover hacia la derecha (+)
            for paso in range(1, 6 - fin[1]):
                if tablero[fila][fin[1] + paso] != 'o':
                    break
                nuevo = mover(tablero, v, '+', paso)
                if nuevo:
                    costo = 6 - paso
                    sucesores.append([f"{v}+{paso}", nuevo, costo])

            # Mover hacia la izquierda (-)
            for paso in range(1, inicio[1] + 1):
                if tablero[fila][inicio[1] - paso] != 'o':
                    break
                nuevo = mover(tablero, v, '-', paso)
                if nuevo:
                    costo = 6 - paso
                    sucesores.append([f"{v}-{paso}", nuevo, costo])

        elif orientacion == 'V':
            col = inicio[1]

            # Mover hacia abajo (+)
            for paso in range(1, 6 - fin[0]):
                if tablero[fin[0] + paso][col] != 'o':
                    break
                nuevo = mover(tablero, v, '+', paso)
                if nuevo:
                    costo = 6 - paso
                    sucesores.append([f"{v}+{paso}", nuevo, costo])

            # Mover hacia arriba (-)
            for paso in range(1, inicio[0] + 1):
                if tablero[inicio[0] - paso][col] != 'o':
                    break
                nuevo = mover(tablero, v, '-', paso)
                if nuevo:
                    costo = 6 - paso
                    sucesores.append([f"{v}-{paso}", nuevo, costo])

    return sucesores

def mover(tablero, vehiculo, direccion, pasos):
    # QUE: Mueve un vehículo en el tablero en la dirección y pasos especificados.
    # POR QUE: Permite generar nuevos estados del tablero al aplicar movimientos válidos de los vehículos.
    import copy
    nuevo_tablero = copy.deepcopy(tablero)

    # Obtener coordenadas del vehículo
    posiciones = [(f, c)
                  for f in range(6)
                  for c in range(6)
                  if tablero[f][c] == vehiculo]

    inicio = min(posiciones)
    fin = max(posiciones)

    # Detectar orientación
    if inicio[0] == fin[0]:
        orientacion = 'H'
    else:
        orientacion = 'V'

    # Borrar vehículo del tablero
    for (f, c) in posiciones:
        nuevo_tablero[f][c] = 'o'

    if orientacion == 'H':
        if direccion == '+':
            nueva_col = fin[1] + pasos
            for (f, c) in posiciones:
                nuevo_tablero[f][c + pasos] = vehiculo

        elif direccion == '-':
            nueva_col = inicio[1] - pasos
            for (f, c) in posiciones:
                nuevo_tablero[f][c - pasos] = vehiculo

    else:  # vertical
        if direccion == '+':
            nueva_fila = fin[0] + pasos
            for (f, c) in posiciones:
                nuevo_tablero[f + pasos][c] = vehiculo

        elif direccion == '-':
            nueva_fila = inicio[0] - pasos
            for (f, c) in posiciones:
                nuevo_tablero[f - pasos][c] = vehiculo

    # Devolver como cadena
    return "".join("".join(fila) for fila in nuevo_tablero)

def aplicar_movimientos(cadena, lista_acciones):
    # QUE: Aplica una lista de movimientos a un estado inicial del tablero.
    # POR QUE: Permite simular una secuencia de movimientos para obtener el estado resultante.
    estado = cadena
    for accion in lista_acciones:
        vehiculo = accion[0]
        direccion = accion[1]
        pasos = int(accion[2:])
        tablero = [list(estado[i*6:(i+1)*6]) for i in range(6)]
        nuevo = mover(tablero, vehiculo, direccion, pasos)
        if nuevo is None:
            raise ValueError(f"Movimiento inválido: {accion}")
        estado = nuevo
    return estado