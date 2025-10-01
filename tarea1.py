#!/usr/bin/env python3
import argparse
import sys

def accion_verify(args):
    # De momento solo imprimimos esto pq es la estructura básica
    print("verify aún no implementado")

def accion_question(args):
    # Aquí igual que la función anterior 
    print("question aún no implementado")

def main():
    parser = argparse.ArgumentParser(
        description="Juego Rush Hour - Sistemas Inteligentes"
    )
    subparsers = parser.add_subparsers(dest="accion", required=True)

    # Estas líneas están configurando un subcomando llamado verify
    parser_verify = subparsers.add_parser("verify", help="Verificar un nivel de Rush Hour")
    parser_verify.add_argument("-s", "--string", required=True, help="Cadena del nivel")
    parser_verify.set_defaults(func=accion_verify)

    # Estas líneas configuran el subcomando question que permite hacer consultas sobre un nivel 
    parser_question = subparsers.add_parser("question", help="Preguntar información sobre un nivel")
    parser_question.add_argument("-s", "--string", required=True, help="Cadena del nivel")
    parser_question.add_argument("--whereis", metavar="VEHICULO", help="Lista de posiciones de un vehículo")
    parser_question.add_argument("--what", metavar="FILA,COL", help="Qué hay en una celda")
    parser_question.add_argument("--size", metavar="VEHICULO", help="Tamaño de un vehículo")
    parser_question.add_argument("--howmany", action="store_true", help="Cantidad de vehículos")
    parser_question.set_defaults(func=accion_question)

    # Parseo y ejecución
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
