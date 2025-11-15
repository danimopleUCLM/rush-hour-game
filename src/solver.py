#!/usr/bin/env python3
import sys
import time
from typing import Optional, List, Dict, Tuple
from succesors import generar_sucesores, es_objetivo

# ID generator (IDs crecientes empezando en 0)
class IDGenerator:
    def __init__(self, start: int = 0):
        self.next_id = start

    def new(self) -> int:
        nid = self.next_id
        self.next_id += 1
        return nid

# instancia global para el módulo (se reinicia al empezar búsquedas)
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
        # ID asignado con la política: ID <- Total de nodos (inicio 0) y se incrementa
        self.id: int = ID_GEN.new()
        # padre: id del nodo padre o None si raíz
        self.padre: Optional[int] = padre_id
        self.estado: str = estado
        self.accion: str = accion if accion is not None else '___'
        self.costo: int = int(costo)
        self.profundidad: int = int(profundidad)
        self.heuristica: int = int(heuristica)
        # valor se asigna después según la estrategia
        self.valor: int = 0

    def camino(self, nodos_index: Dict[int, "Nodo"]) -> List["Nodo"]:
       
        # Devuelve la lista de nodos (objetos Nodo) desde la raíz hasta este nodo.
        # nodos_index: diccionario id -> Nodo para resolver referencias padre -> objeto.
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
        # Formato requerido: [ID,PADRE,ACCIÓN,ESTADO,COSTO,PROFUNDIDAD,HEURISTICA,VALOR]
        return f"[{self.id},{padre_str},{self.accion},{self.estado},{self.costo},{self.profundidad},{self.heuristica},{self.valor}]"

# Frontera: lista ordenada por (valor, id)
class Frontera:
    def __init__(self):
        # lista de tuples ((valor, id), nodo)
        self._lista: List[Tuple[Tuple[int,int], Nodo]] = []

    def vacia(self) -> bool:
        return len(self._lista) == 0

    def insertar(self, nodo: Nodo) -> None:
        # Inserta manteniendo orden ascendente por (valor, id).
        key = (nodo.valor, nodo.id)
        lo = 0
        hi = len(self._lista)
        while lo < hi:
            mid = (lo + hi) // 2
            if self._lista[mid][0] < key:
                lo = mid + 1
            else:
                hi = mid
        self._lista.insert(lo, (key, nodo))

    def pop(self) -> Optional[Nodo]:
        if not self._lista:
            return None
        return self._lista.pop(0)[1]

    def __len__(self) -> int:
        return len(self._lista)

    def __repr__(self) -> str:
        return f"Frontera(len={len(self._lista)})"

# Estadísticas
class Estadisticas:
    def __init__(self):
        self.t0: float = 0.0
        self.t1: float = 0.0
        self.TN: int = 0  # nodos generados total
        self.CN: int = 0  # nodos podados
        self.EN: int = 0  # nodos expandidos
        self.DF: int = 0  # profundidad máxima alcanzada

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

def crear_nodo_raiz(estado_inicial: str) -> Nodo:
    nodo = Nodo(padre_id=None, estado=estado_inicial, accion='___', costo=0, profundidad=0, heuristica=0)
    return nodo

# Ayudas para detectar ciclos en DFS (mira hacia atrás en los padres)
def es_ciclo(estado_check: str, nodo_actual: Nodo, index_nodos: Dict[int, Nodo]) -> bool:
    curr = nodo_actual
    while curr is not None:
        if curr.estado == estado_check:
            return True
        if curr.padre is None:
            break
        curr = index_nodos.get(curr.padre)
    return False

# Algoritmo de búsqueda general
def buscar(estado_inicial: str, estrategia: str, depth_limit: Optional[int] = None) -> Tuple[Optional[Nodo], Estadisticas, Dict[int, Nodo]]:

    estrategia = estrategia.upper()
    if estrategia not in ('BFS','DFS','UC'):
        raise ValueError("Estrategia desconocida. Use BFS, DFS o UC.")

    reiniciar_ids(0)
    stats = Estadisticas()
    stats.iniciar()

    raiz = crear_nodo_raiz(estado_inicial)
    
    if estrategia == 'BFS':
        raiz.valor = raiz.profundidad
    elif estrategia == 'DFS':
        raiz.valor = -raiz.profundidad
    else:  # UC
        raiz.valor = raiz.costo

    nodos_index: Dict[int, Nodo] = {raiz.id: raiz}
    frontera = Frontera()
    frontera.insertar(raiz)

    if estrategia == 'UC':
        visited_cost: Dict[str,int] = {raiz.estado: raiz.costo}
        visited_set = None
    elif estrategia == 'BFS':
        visited_set = set([raiz.estado])
        visited_cost = None
    else:
        visited_set = None
        visited_cost = None

    stats.TN = 1 
    solucion = None

    while not frontera.vacia():
        nodo = frontera.pop()

        if es_objetivo(nodo.estado):
            solucion = nodo
            break

        stats.EN += 1 

        sucesores = generar_sucesores(nodo.estado)
        for accion, nuevo_estado, costo_accion in sucesores:
            nuevo_coste = nodo.costo + costo_accion
            nueva_prof = nodo.profundidad + 1

            # CREAR EL NODO PRIMERO (antes de cualquier poda)
            hijo = Nodo(padre_id=nodo.id, estado=nuevo_estado, accion=accion, 
                        costo=nuevo_coste, profundidad=nueva_prof, heuristica=0)
            
            # Asignar valor según estrategia
            if estrategia == 'BFS':
                hijo.valor = hijo.profundidad
            elif estrategia == 'DFS':
                hijo.valor = -hijo.profundidad
            else:  # UC
                hijo.valor = hijo.costo

            # Registrar el nodo Y incrementar TN
            nodos_index[hijo.id] = hijo
            stats.TN += 1
            stats.DF = max(stats.DF, hijo.profundidad)

            # AHORA SÍ: decidir si se poda
            podar = False
            
            # poda por profundidad en DFS con límite
            if estrategia == 'DFS' and depth_limit is not None and nueva_prof > depth_limit:
                stats.CN += 1
                podar = True
            
            # Lógica de Poda por estado repetido
            if not podar:
                if estrategia == 'UC':
                    prev_cost = visited_cost.get(nuevo_estado)
                    if prev_cost is not None and nuevo_coste >= prev_cost:
                        stats.CN += 1
                        podar = True
                elif estrategia == 'BFS':  
                    if nuevo_estado in visited_set:
                        stats.CN += 1
                        podar = True
                elif estrategia == 'DFS':
                    if es_ciclo(nuevo_estado, nodo, nodos_index):
                        stats.CN += 1
                        podar = True

            # Si se poda, NO insertarlo en frontera
            if podar:
                continue

            # Si NO se poda, insertar en frontera
            frontera.insertar(hijo)

            if estrategia == 'UC':
                visited_cost[nuevo_estado] = nuevo_coste
            elif estrategia == 'BFS': 
                visited_set.add(nuevo_estado)
            # En DFS no usamos set global

    stats.detener()
    return solucion, stats, nodos_index