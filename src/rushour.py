#!/usr/bin/env python3
import sys
from consultas import verificar_nivel, accion_question
from succesors import es_objetivo, generar_sucesores, aplicar_movimientos

def main():
    # QUE: Función principal que procesa los argumentos de línea de comandos y ejecuta la acción solicitada (verify, question o successors).
    # POR QUE: Permite invocar el programa desde la terminal con la sintaxis esperada y manejar diferentes acciones de forma unificada.

    if len(sys.argv) < 4:
        print("Uso: python3 rushhour.py <acción> -s <cadena> [opciones]")
        sys.exit(1)

    # Guarda el primer argumento 
    accion = sys.argv[1]
    if "-s" not in sys.argv:
        print("Falta el parámetro -s")
        sys.exit(1)

    cadena = sys.argv[sys.argv.index("-s") + 1]

    # verify 
    if accion == "verify":
        print(verificar_nivel(cadena))

    # question 
    elif accion == "question":
        parametros = sys.argv[sys.argv.index("-s") + 2:]

        # Comprobar si se pide --goal
        if "--goal" in parametros:
            print("TRUE" if es_objetivo(cadena) else "FALSE")

        # Comprobar si se pide --move
        elif "--move" in parametros:
            try:
                idx = parametros.index("--move")
                lista_acciones = parametros[idx + 1].split(",")
                resultado = aplicar_movimientos(cadena, lista_acciones)
                print(resultado)
            except Exception as e:
                print(f"Error en movimientos: {e}")

        else:
            accion_question(cadena, parametros)

    # successors 
    elif accion == "successors":
        # Llama a 'generar_sucesores' (de succesors.py) para obtener la lista de movimientos.
        sucesores = generar_sucesores(cadena)
        # Recorre la lista de sucesores.
        for accion, nuevo_estado, costo in sucesores:
            # Imprime cada uno con el formato [acción, estado, costo].
            print(f"[{accion},{nuevo_estado},{costo}]")

    else:
        print("Acción no reconocida")

if __name__ == "__main__":
    main()
