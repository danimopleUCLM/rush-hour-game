#!/usr/bin/env python3
import sys
import time
from typing import Optional, List, Dict, Tuple, Set
from succesors import generar_sucesores, es_objetivo

# ID generator (IDs crecientes empezando en 0)
class IDGenerator:
    def __init__(self, start: int = 0):
        self.next_id = start

    def new(self) -> int:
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
        self._lista: List[Tuple[Tuple[int,int], Nodo]] = []

    def vacia(self) -> bool:
        return len(self._lista) == 0

    def insertar(self, nodo: Nodo) -> None:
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

def crear_nodo_raiz(estado_inicial: str) -> Nodo:
    nodo = Nodo(padre_id=None, estado=estado_inicial, accion='___', costo=0, profundidad=0, heuristica=0)
    return nodo

def construir_ancestros(nodo_actual: Nodo, index_nodos: Dict[int, Nodo]) -> Set[str]:
    # Construye el conjunto de estados ancestros desde la raíz hasta nodo_actual (incluido)
    ancestros = set()
    curr = nodo_actual
    while curr is not None:
        ancestros.add(curr.estado)
        if curr.padre is None:
            break
        curr = index_nodos.get(curr.padre)
    return ancestros

# Algoritmo de búsqueda general
def buscar(estado_inicial: str, estrategia: str, depth_limit: Optional[int] = None) -> Tuple[Optional[Nodo], Estadisticas, Dict[int, Nodo]]:

    estrategia = estrategia.upper()
    if estrategia not in ('BFS','DFS','UC','UCS'):
        raise ValueError("Estrategia desconocida. Use BFS, DFS o UC.")

    # Normalizar UC y UCS
    if estrategia == 'UCS':
        estrategia = 'UC'

    reiniciar_ids(0)
    stats = Estadisticas()
    stats.iniciar()

    raiz = crear_nodo_raiz(estado_inicial)
    
    if estrategia == 'BFS':
        raiz.valor = raiz.profundidad  # BFS ordena por profundidad
    elif estrategia == 'DFS':
        raiz.valor = -raiz.profundidad
    else:  # UC
        raiz.valor = raiz.costo

    nodos_index: Dict[int, Nodo] = {raiz.id: raiz}
    frontera = Frontera()
    frontera.insertar(raiz)

    # closed: almacena el mejor valor visto para cada estado
    # Para UC: almacena el costo
    # Para BFS/DFS: almacena abs(valor) = profundidad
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
        if estrategia == 'UC':
            # UCS compara por costo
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
            abs_value = abs(nodo.valor)
            if nodo.estado in closed:
                if abs_value >= closed[nodo.estado]:
                    stats.CN += 1
                    continue
                else:
                    closed[nodo.estado] = abs_value
            else:
                closed[nodo.estado] = abs_value

        stats.EN += 1
        if nodo.profundidad > stats.DF:
            stats.DF = nodo.profundidad

        sucesores = generar_sucesores(nodo.estado)
        # Ordenar sucesores para orden determinístico
        sucesores.sort(key=lambda t: (t[0], t[1]))
        
        for accion, nuevo_estado, costo_accion in sucesores:
            nuevo_coste = nodo.costo + costo_accion
            nueva_prof = nodo.profundidad + 1
           
            # creo el nodo
            hijo = Nodo(padre_id=nodo.id, estado=nuevo_estado, accion=accion, 
                        costo=nuevo_coste, profundidad=nueva_prof, heuristica=0)
            
            # Asignar valor según estrategia
            if estrategia == 'BFS':
                hijo.valor = hijo.profundidad  # BFS ordena por profundidad
            elif estrategia == 'DFS':
                hijo.valor = -hijo.profundidad
            else:  # UC
                hijo.valor = hijo.costo

            # Registrar el nodo Y incrementar TN
            nodos_index[hijo.id] = hijo
            stats.TN += 1
            
            if hijo.profundidad > stats.DF:
                stats.DF = hijo.profundidad

            # Decidir si se poda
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