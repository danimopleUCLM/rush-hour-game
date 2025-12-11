#!/usr/bin/env python3
from consultas import obtener_posiciones

FILAS = 6
COLUMNAS = 6

def es_objetivo(cadena):
    # QUE: Comprueba si el nivel representado por la cadena está en estado objetivo (resuelto).
    # POR QUE: Permite determinar si el jugador ha alcanzado la meta del juego.
    
    # OPTIMIZACIÓN: Búsqueda de meta directa. 
    # verifico directamente si 'A' está en la casilla de salida (índice 17).
    # La casilla (2,5) corresponde al índice 2*6 + 5 = 17 en la cadena plana.
    return len(cadena) > 17 and cadena[17] == 'A'

def generar_sucesores(cadena):
    # QUE: Genera todos los estados sucesores posibles desde el estado actual del tablero.
    # POR QUE: Es fundamental para explorar el espacio de estados en algoritmos de búsqueda y encontrar soluciones al juego.

    # OPTIMIZACIÓN: Sin conversiones repetidas y Movimientos directos.
    # Trabajo con una lista plana para evitar conversiones matriz<->cadena constantes.
    tablero = list(cadena)
    vehiculos = {}

    # 1 Identificar vehículos y sus posiciones (Escaneo único)
    for i, c in enumerate(tablero):
        if c != 'o':
            if c not in vehiculos:
                vehiculos[c] = []
            vehiculos[c].append(i)

    sucesores = []

    # 2 Para cada vehículo (en orden alfabético)
    for v in sorted(vehiculos.keys()): 
        indices = vehiculos[v]
        inicio = indices[0]
        fin = indices[-1]

        # Calculo coordenadas para lógica de límites
        fila_inicio, col_inicio = divmod(inicio, 6)
        fila_fin, col_fin = divmod(fin, 6)

        # Detecto la orientación
        # Si están en la misma fila (indices contiguos por 1), es Horizontal
        if col_inicio != col_fin:
            orientacion = 'H'  
        else:
            orientacion = 'V' 

        # 3 Calculo movimientos posibles
        if orientacion == 'H':
            # Mover hacia la derecha (+)
            # Comprobamos espacios libres a la derecha hasta el final de la fila (columna 5)
            for paso in range(1, 6 - col_fin): 
                idx_destino = fin + paso
                if tablero[idx_destino] != 'o':
                    break # Bloqueado
                
                # Generar nuevo estado directamente
                nuevo_tablero = list(tablero) # Copia rápida
                # Borrar antigua posición
                for k in indices: nuevo_tablero[k] = 'o'
                # Poner nueva posición
                for k in indices: nuevo_tablero[k + paso] = v
                
                nuevo_estado = "".join(nuevo_tablero)
                costo = 6 - paso 
                sucesores.append([f"{v}+{paso}", nuevo_estado, costo])

            # Mover hacia la izquierda (-)
            # Compruebo espacios libres a la izquierda hasta el inicio de la fila (columna 0)
            for paso in range(1, col_inicio + 1):
                idx_destino = inicio - paso
                if tablero[idx_destino] != 'o':
                    break # Bloqueado
                
                # Generar nuevo estado directamente
                nuevo_tablero = list(tablero)
                for k in indices: nuevo_tablero[k] = 'o'
                for k in indices: nuevo_tablero[k - paso] = v
                
                nuevo_estado = "".join(nuevo_tablero)
                costo = 6 - paso 
                sucesores.append([f"{v}-{paso}", nuevo_estado, costo])

        elif orientacion == 'V':
            # Mover hacia arriba (+) (Índice disminuye en 6 por paso)
            for paso in range(1, fila_inicio + 1):
                idx_destino = inicio - (paso * 6)
                if tablero[idx_destino] != 'o':
                    break
                
                nuevo_tablero = list(tablero)
                for k in indices: nuevo_tablero[k] = 'o'
                for k in indices: nuevo_tablero[k - (paso * 6)] = v

                nuevo_estado = "".join(nuevo_tablero)
                costo = 6 - paso
                sucesores.append([f"{v}+{paso}", nuevo_estado, costo])

            # Mover hacia abajo (-) (Índice aumenta en 6 por paso)
            for paso in range(1, 6 - fila_fin):
                idx_destino = fin + (paso * 6)
                if tablero[idx_destino] != 'o':
                    break
                
                nuevo_tablero = list(tablero)
                for k in indices: nuevo_tablero[k] = 'o'
                for k in indices: nuevo_tablero[k + (paso * 6)] = v

                nuevo_estado = "".join(nuevo_tablero)
                costo = 6 - paso
                sucesores.append([f"{v}-{paso}", nuevo_estado, costo])

    return sucesores

# Mueve un vehículo en el tablero
def mover(tablero, vehiculo, direccion, pasos):
    # QUE: Mueve un vehículo en el tablero en la dirección y pasos especificados.
    # POR QUE: Permite generar nuevos estados del tablero al aplicar movimientos válidos de los vehículos.
    
    nuevo_tablero = [fila.copy() for fila in tablero]
    # Obtener coordenadas del vehículo
    posiciones = [(f, c)
                  for f in range(6)
                  for c in range(6)
                  if tablero[f][c] == vehiculo] 
    
    if not posiciones:
        return None

    inicio = min(posiciones)
    fin = max(posiciones)

    # Detectar orientación
    if inicio[0] == fin[0]:
        orientacion = 'H'
    else:
        orientacion = 'V'

    # Borrar vehículo del tablero nuevo
    for (f, c) in posiciones:
        nuevo_tablero[f][c] = 'o'

    if orientacion == 'H':
        if direccion == '+':
            # Mover derecha
            for (f, c) in posiciones:
                nc = c + pasos
                if not (0 <= nc < 6) or nuevo_tablero[f][nc] != 'o':
                    return None
                nuevo_tablero[f][nc] = vehiculo

        elif direccion == '-':
            # Mover izquierda
            for (f, c) in posiciones:
                nc = c - pasos
                if not (0 <= nc < 6) or nuevo_tablero[f][nc] != 'o':
                    return None
                nuevo_tablero[f][nc] = vehiculo

    else:  # vertical
        if direccion == '+':
            # Mover arriba (disminuye fila)
            for (f, c) in posiciones:
                nf = f - pasos
                if not (0 <= nf < 6) or nuevo_tablero[nf][c] != 'o':
                    return None
                nuevo_tablero[nf][c] = vehiculo

        elif direccion == '-':
            # Mover abajo (aumenta fila)
            for (f, c) in posiciones:
                nf = f + pasos
                if not (0 <= nf < 6) or nuevo_tablero[nf][c] != 'o':
                    return None
                nuevo_tablero[nf][c] = vehiculo

    # Devolver como cadena
    return "".join("".join(fila) for fila in nuevo_tablero)

def aplicar_movimientos(cadena, lista_acciones):
    # QUE: Aplica una lista de movimientos a un estado inicial del tablero.
    # POR QUE: Permite simular una secuencia de movimientos para obtener el estado resultante.
    
    estado = cadena
    for accion in lista_acciones:
        vehiculo = accion[0] # El primer carácter es el vehículo
        direccion = accion[1] # El segundo carácter es la dirección
        pasos = int(accion[2:]) # El resto es el número de pasos
        tablero = [list(estado[i*6:(i+1)*6]) for i in range(6)] # Convertir cadena a matriz 6x6
        nuevo = mover(tablero, vehiculo, direccion, pasos)
        if nuevo is None: 
            raise ValueError(f"Movimiento inválido: {accion}")
        estado = nuevo
    return estado