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