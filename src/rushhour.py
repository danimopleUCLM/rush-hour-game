#!/usr/bin/env python3
import sys
from consultas import verificar_nivel, accion_question
from succesors import es_objetivo  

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
        if "--goal" in parametros:  
            print("TRUE" if es_objetivo(cadena) else "FALSE")
        else:
            accion_question(cadena, parametros)
    else:
        print("Acción no reconocida")

if __name__ == "__main__":
    main()
