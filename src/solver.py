#!/usr/bin/env python3

# Commit 1 - Estructuras base para el solver:
#  - Nodo (id, padre, estado, accion, costo, profundidad, heuristica, valor)
#  - Frontera (inserción ordenada por (valor, id))
#  - Estadisticas
#  - ID generator / helpers

from bisect import bisect_left
import time
from typing import Optional, List, Dict, Tuple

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
# Inserción ordenada para evitar ordenar cada vez.
class Frontera:
    def __init__(self):
        # lista de tuples ((valor, id), nodo)
        self._lista: List[Tuple[Tuple[int,int], Nodo]] = []

    def vacia(self) -> bool:
        return len(self._lista) == 0

    def insertar(self, nodo: Nodo) -> None:
        
        # Inserta manteniendo orden ascendente por (valor, id).
        # Usamos bisect_left sobre claves (valor,id).
        key = (nodo.valor, nodo.id)
        # Construyo lista de claves para bisect (evitar construir cada vez: hacemos búsqueda manual)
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
        # Extrae y devuelve el primer nodo (menor (valor,id)).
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

# Helpers: reiniciar ID global y crear nodo raíz
def reiniciar_ids(start: int = 0):
    # Reinicia el generador de ids (usarlo al comenzar una búsqueda).
    global ID_GEN
    ID_GEN = IDGenerator(start)

def crear_nodo_raiz(estado_inicial: str) -> Nodo:
    # Crea el nodo raíz con la acción '___', costo 0, profundidad 0 y heurística 0.
    # padre_id = None
    nodo = Nodo(padre_id=None, estado=estado_inicial, accion='___', costo=0, profundidad=0, heuristica=0)
    # valor se seteará según la estrategia en el algoritmo
    return nodo
