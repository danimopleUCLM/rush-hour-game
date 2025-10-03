#!/usr/bin/env python3
import argparse
import sys
import re

def verificar_nivel(cadena):
    # 1. Verificar tamaño
    if len(cadena) != 36:
        return 1

    # 2. Verificar caracteres válidos
    if not re.fullmatch(r"[A-Zo]+", cadena):
        return 2

    # 3. Verificar que esté el coche rojo 'A'
    if 'A' not in cadena:
        return 3

    # Transformar cadena a tablero 6x6
    tablero = [list(cadena[i*6:(i+1)*6]) for i in range(6)]

    # 4. Verificar que el coche rojo esté en la fila de salida (fila 2, índice 2)
    posiciones_A = [(f, c) for f in range(6) for c in range(6) if tablero[f][c] == 'A']
    filas_A = {f for f, c in posiciones_A}
    if 2 not in filas_A:
        return 4

    # 5. Verificar que A esté en horizontal
    # si todas sus casillas tienen la misma fila, está horizontal
    if len(filas_A) != 1:
        return 5

    # 6 y 7. Verificar vehículos
    vistos = {}
    for f in range(6):
        for c in range(6):
            letra = tablero[f][c]
            if letra == 'o':
                continue
            if letra not in vistos:
                vistos[letra] = []
            vistos[letra].append((f, c))

    # comprobar cada vehículo
    for vehiculo, posiciones in vistos.items():
        posiciones.sort()
        # calcular tamaño
        tam = len(posiciones)
        if tam < 2 or tam > 3:
            return 6

        # comprobar contigüidad
        filas = [f for f, c in posiciones]
        cols = [c for f, c in posiciones]

        if len(set(filas)) == 1:
            # horizontal: columnas consecutivas
            if sorted(cols) != list(range(min(cols), min(cols)+tam)):
                return 7
        elif len(set(cols)) == 1:
            # vertical: filas consecutivas
            if sorted(filas) != list(range(min(filas), min(filas)+tam)):
                return 7
        else:
            # ni todas en la misma fila ni todas en la misma col
            return 7

    # Si todo está bien
    return 0

# Acciones para los subcomandos
def accion_verify(args):
    cadena = args.string
    resultado = verificar_nivel(cadena)
    print(resultado)

def accion_question(args):
    # Placeholder (se implementará en Commit 4)
    print("question aún no implementado")

def main():
    parser = argparse.ArgumentParser(
        description="Juego Rush Hour - Sistemas Inteligentes"
    )
    subparsers = parser.add_subparsers(dest="accion", required=True)

    # Subparser para verify
    parser_verify = subparsers.add_parser("verify", help="Verificar un nivel de Rush Hour")
    parser_verify.add_argument("-s", "--string", required=True, help="Cadena del nivel")
    parser_verify.set_defaults(func=accion_verify)

    # Subparser para question
    parser_question = subparsers.add_parser("question", help="Preguntar información sobre un nivel")
    parser_question.add_argument("-s", "--string", required=True, help="Cadena del nivel")
    parser_question.add_argument("--whereis", metavar="VEHICULO", help="Lista de posiciones de un vehículo")
    parser_question.add_argument("--what", metavar="FILA,COL", help="Qué hay en una celda")
    parser_question.add_argument("--size", metavar="VEHICULO", help="Tamaño de un vehículo")
    parser_question.add_argument("--howmany", action="store_true", help="Cantidad de vehículos")
    parser_question.set_defaults(func=accion_question)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
