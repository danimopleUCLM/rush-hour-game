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
    
    # De momento, si pasa las tres comprobaciones, devolvemos 0
    return 0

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
