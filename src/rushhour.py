#!/usr/bin/env python3
import sys
from consultas import verificar_nivel, accion_question
from succesors import es_objetivo, generar_sucesores, aplicar_movimientos
from solver import buscar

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
    elif accion == "solver":
        # Verificamos los parámetros obligatorios y opcionales
        if "--strategy" not in sys.argv:
            print("Falta el parámetro --strategy (BFS, DFS, UC, GBF o ASTAR)")
            sys.exit(1)

        algoritmo = sys.argv[sys.argv.index("--strategy") + 1].upper()
        limite = None
        heuristica = 0
        
        # Comprobamos si el flag --stats está presente
        mostrar_stats = "--stats" in sys.argv

        if "--depth" in sys.argv:
            try:
                # El parámetro --depth es para la estrategia DFS 
                limite = int(sys.argv[sys.argv.index("--depth") + 1])
            except:
                print("Error: el parámetro --depth debe ser un número entero")
                sys.exit(1)
        
        # Nuevo parámetro --heuristic para estrategias informadas
        if "--heuristic" in sys.argv:
            try:
                heuristica = int(sys.argv[sys.argv.index("--heuristic") + 1])
            except:
                print("Error: el parámetro --heuristic debe ser un número entero")
                sys.exit(1)

        # Ejecuto la búsqueda con el solver externo
        # Pasamos la heurística como nuevo argumento
        solucion, stats, nodos = buscar(cadena, algoritmo, limite, heuristica)

        if solucion:
            # Imprimo la secuencia de nodos del camino solución 
            camino = solucion.camino(nodos)
            for nodo in camino:
                print(nodo)
        else:
            print("No se encontró solución.")

        # Si se especificó --stats, imprimir las estadísticas al final 
        if mostrar_stats:
            # El formato de estadísticas debe coincidir con el del PDF 
            print(f"ET: {stats.tiempo_microsegundos()}") 
            print(f"TN: {stats.TN}") 
            print(f"EN: {stats.EN}") 
            print(f"CN: {stats.CN}") 
            print(f"DF: {stats.DF}") 
    else:
        print("Acción no reconocida")

if __name__ == "__main__":
    main()
