#!/usr/bin/env python3
import sys
import time
import heapq # OPTIMIZACIÓN: Necesario para la Frontera más rápida
from typing import Optional, List, Dict, Tuple, Set
from succesors import generar_sucesores, es_objetivo

# ID generator (IDs crecientes empezando en 0)
class IDGenerator:
    def __init__(self, start: int = 0):
        self.next_id = start

    def new(self) -> int:
        # QUE: Genera un nuevo identificador único secuencial.
        # POR QUE: Necesario para diferenciar nodos y asegurar orden estable en la frontera.
        nid = self.next_id
        self.next_id += 1
        return nid

# instancia global (se reinicia al empezar búsquedas)
ID_GEN = IDGenerator(0)

# Nodo del árbol de búsqueda
class Nodo:
    def __init__(self,
                 padre_id: Optional[int],
                 estado: str,
                 accion: str,
                 costo: int,
                 profundidad: int,
                 heuristica: int = 0):
        self.id: int = ID_GEN.new()
        self.padre: Optional[int] = padre_id
        self.estado: str = estado
        self.accion: str = accion if accion is not None else '___'
        self.costo: int = int(costo)
        self.profundidad: int = int(profundidad)
        self.heuristica: int = int(heuristica)
        self.valor: int = 0

    def camino(self, nodos_index: Dict[int, "Nodo"]) -> List["Nodo"]:
        # QUE: Reconstruye la ruta desde el nodo raíz hasta este nodo.
        # POR QUE: Permite recuperar la secuencia de pasos de la solución una vez encontrada.
        camino: List[Nodo] = []
        actual: Optional[Nodo] = self
        while actual is not None:
            camino.append(actual)
            if actual.padre is None:
                break
            actual = nodos_index.get(actual.padre)
        camino.reverse()
        return camino

    def __repr__(self) -> str:
        padre_str = 'none' if self.padre is None else str(self.padre)
        return f"[{self.id},{padre_str},{self.accion},{self.estado},{self.costo},{self.profundidad},{self.heuristica},{self.valor}]"

# Frontera: lista ordenada por (valor, id)
class Frontera:
    def __init__(self):
        # OPTIMIZACIÓN: Uso una lista normal pero la gestionaré con heapq
        self._lista = []

    def vacia(self) -> bool:
        # QUE: Verifica si la frontera no tiene nodos pendientes.
        # POR QUE: Condición de parada si no se encuentra solución.
        return len(self._lista) == 0

    def insertar(self, nodo: Nodo) -> None:
        # QUE: Añade un nodo a la frontera manteniendo la propiedad de heap.
        # POR QUE: Permite mantener los nodos ordenados por prioridad de forma eficiente (O(log N)).
        
        # OPTIMIZACIÓN: Frontera más rápida usando heap.
        # Insertar es O(log N) en lugar de O(N).
        # Guardo la tupla (valor, id, nodo) para asegurar orden estable y evitar comparar Nodos.
        heapq.heappush(self._lista, (nodo.valor, nodo.id, nodo))

    def pop(self) -> Optional[Nodo]:
        # QUE: Extrae y devuelve el nodo con mayor prioridad (menor valor) de la frontera.
        # POR QUE: Selecciona el siguiente mejor candidato para expandir según la estrategia.
        if not self._lista:
            return None
        # OPTIMIZACIÓN: Sacar el elemento de menor valor es O(log N).
        # heappop devuelve (valor, id, nodo), retornamos solo el nodo (índice 2).
        return heapq.heappop(self._lista)[2]

    def __len__(self) -> int:
        return len(self._lista)

    def __repr__(self) -> str:
        return f"Frontera(len={len(self._lista)})"

# Estadísticas
class Estadisticas:
    def __init__(self):
        self.t0: float = 0.0
        self.t1: float = 0.0
        self.TN: int = 0
        self.CN: int = 0
        self.EN: int = 0
        self.DF: int = 0

    def iniciar(self):
        self.t0 = time.time()

    def detener(self):
        self.t1 = time.time()

    def tiempo_microsegundos(self) -> int:
        return int((self.t1 - self.t0) * 1_000_000)

# Ayudas 
def reiniciar_ids(start: int = 0):
    global ID_GEN
    ID_GEN = IDGenerator(start)

def crear_nodo_raiz(estado_inicial: str, estrategia: str, heuristica_tipo: int) -> Nodo:
    # QUE: Inicializa el primer nodo del árbol de búsqueda con el estado inicial.
    # POR QUE: Establece el punto de partida y calcula su heurística inicial si es necesaria.
    
    # Calculo heurística inicial si la estrategia lo requiere
    h = 0
    if estrategia in ('GBF', 'ASTAR'):
        h = calcular_heuristica(estado_inicial, heuristica_tipo)

    nodo = Nodo(padre_id=None, estado=estado_inicial, accion='___', costo=0, profundidad=0, heuristica=h)
    return nodo

def calcular_heuristica(estado: str, tipo: int) -> int:
    # QUE: Calcula una estimación del costo restante para llegar a la solución.
    # POR QUE: Proporciona información a los algoritmos informados para guiar la búsqueda hacia la meta.
    
    # Obtengo la fila de salida (fila 2, índices 12 a 17)
    fila_salida = estado[12:18]
    
    # Busco dónde está el frente del coche A.
    # 'A' ocupa 2 posiciones. rfind busca la última ocurrencia, que corresponde a la parte derecha (frente) del coche.
    try:
        pos_frente_A = fila_salida.rfind('A') 
    except ValueError:
        return 0 

    # Heurística 0: Número de casillas a la derecha del coche rojo A.
    # La meta está en el índice 5.
    h0 = 5 - pos_frente_A
    
    if tipo == 0:
        return h0

    # Heurística 1: Número de coches que hay que mover (bloqueos).
    # Contamos vehículos únicos (distintos de 'o' y 'A') a la derecha de A.
    bloqueos = 0
    coches_vistos = set()
    
    for i in range(pos_frente_A + 1, 6):
        char = fila_salida[i]
        if char != 'o' and char != 'A':
            if char not in coches_vistos:
                coches_vistos.add(char)
                bloqueos += 1
    
    h1 = bloqueos 
    
    if tipo == 1:
        return h1
        
    # Heurística 2: Suma de las dos anteriores.
    if tipo == 2:
        return h0 + h1
        
    return 0

def construir_ancestros(nodo_actual: Nodo, index_nodos: Dict[int, Nodo]) -> Set[str]:
    # QUE: Construye el conjunto de estados ancestros desde la raíz hasta el nodo actual.
    # POR QUE: Útil para verificar ciclos en la rama actual (si se requiriera).
    ancestros = set()
    curr = nodo_actual
    while curr is not None:
        ancestros.add(curr.estado)
        if curr.padre is None:
            break
        curr = index_nodos.get(curr.padre)
    return ancestros

# Algoritmo de búsqueda general
def buscar(estado_inicial: str, estrategia: str, depth_limit: Optional[int] = None, heuristica_tipo: int = 0) -> Tuple[Optional[Nodo], Estadisticas, Dict[int, Nodo]]:
    # QUE: Ejecuta el ciclo principal de búsqueda para encontrar la solución según la estrategia dada.
    # POR QUE: Coordina la inicialización, el bucle de frontera y la expansión de nodos hasta encontrar el objetivo.

    estrategia = estrategia.upper()
    if estrategia not in ('BFS','DFS','UC','UCS', 'GBF', 'ASTAR'):
        raise ValueError("Estrategia desconocida. Use BFS, DFS, UC, GBF o ASTAR.")

    # Normalizar UC y UCS
    if estrategia == 'UCS':
        estrategia = 'UC'

    reiniciar_ids(0)
    stats = Estadisticas()
    stats.iniciar()

    # Paso estrategia y tipo de heurística para calcular la H inicial correctamente
    raiz = crear_nodo_raiz(estado_inicial, estrategia, heuristica_tipo)
    
    # Asignación de valor inicial según estrategia
    if estrategia == 'BFS':
        raiz.valor = raiz.profundidad  # BFS ordena por profundidad
    elif estrategia == 'DFS':
        raiz.valor = -raiz.profundidad
    elif estrategia == 'UC':
        raiz.valor = raiz.costo
    elif estrategia == 'GBF':
        raiz.valor = raiz.heuristica   # Voraz usa solo la heurística
    elif estrategia == 'ASTAR':
        raiz.valor = raiz.costo + raiz.heuristica # A* usa costo + heurística

    nodos_index: Dict[int, Nodo] = {raiz.id: raiz}
    frontera = Frontera()
    frontera.insertar(raiz)

    # closed: almacena el mejor valor visto para cada estado
    # Para UC y A*: almacena el costo (g) para permitir re-expansión si se encuentra camino más corto
    # Para BFS/DFS: almacena abs(valor) = profundidad
    # Para GBF: almacena 0 (solo importa si ha sido visitado)
    closed: Dict[str, int] = {}

    stats.TN = 1 
    solucion = None

    while not frontera.vacia():
        nodo = frontera.pop()

        if es_objetivo(nodo.estado):
            solucion = nodo
            break

        # Poda por profundidad ANTES de expandir (solo para DFS)
        if estrategia == 'DFS' and depth_limit is not None:
            if nodo.profundidad == depth_limit:
                stats.CN += 1
                continue

        # Poda usando closed según estrategia
        if estrategia in ('UC', 'ASTAR'):
            # UC y A* comparan por costo (g)
            if nodo.estado in closed:
                if nodo.costo >= closed[nodo.estado]:
                    stats.CN += 1
                    continue
                else:
                    closed[nodo.estado] = nodo.costo
            else:
                closed[nodo.estado] = nodo.costo
        else:
            # BFS y DFS comparan por abs(valor) = profundidad
            # GBF simplemente chequea visita
            abs_value = abs(nodo.valor)
            
            if nodo.estado in closed:
                # Si es GBF y ya está cerrado, podar.
                if estrategia == 'GBF':
                     stats.CN += 1
                     continue
                     
                # Para BFS/DFS, chequeo estándar de profundidad
                if abs_value >= closed[nodo.estado]:
                    stats.CN += 1
                    continue
                else:
                    closed[nodo.estado] = abs_value
            else:
                if estrategia == 'GBF':
                     closed[nodo.estado] = 0
                else:
                     closed[nodo.estado] = abs_value

        stats.EN += 1
        if nodo.profundidad > stats.DF:
            stats.DF = nodo.profundidad

        sucesores = generar_sucesores(nodo.estado)
        # Ordeno sucesores para orden determinístico
        sucesores.sort(key=lambda t: (t[0], t[1]))
        
        for accion, nuevo_estado, costo_accion in sucesores:
            nuevo_coste = nodo.costo + costo_accion
            nueva_prof = nodo.profundidad + 1
            
            # Calculo heurística solo si la estrategia lo requiere
            h = 0
            if estrategia in ('GBF', 'ASTAR'):
                h = calcular_heuristica(nuevo_estado, heuristica_tipo)
           
            # creo el nodo
            hijo = Nodo(padre_id=nodo.id, estado=nuevo_estado, accion=accion, 
                        costo=nuevo_coste, profundidad=nueva_prof, heuristica=h)
            
            # Asigno valor según estrategia
            if estrategia == 'BFS':
                hijo.valor = hijo.profundidad  # BFS ordena por profundidad
            elif estrategia == 'DFS':
                hijo.valor = -hijo.profundidad
            elif estrategia == 'UC':
                hijo.valor = hijo.costo
            elif estrategia == 'GBF':
                hijo.valor = hijo.heuristica
            elif estrategia == 'ASTAR':
                hijo.valor = hijo.costo + hijo.heuristica

            # Registro el nodo y incremento TN
            nodos_index[hijo.id] = hijo
            stats.TN += 1
            
            if hijo.profundidad > stats.DF:
                stats.DF = hijo.profundidad

            # Decido si se poda
            podar = False
            
            # Poda por profundidad en DFS con límite
            if estrategia == 'DFS' and depth_limit is not None:
                if hijo.profundidad > depth_limit:
                    stats.CN += 1
                    podar = True

            # Si NO se poda, insertar en frontera
            if not podar:
                frontera.insertar(hijo)

    stats.detener()
    return solucion, stats, nodos_index