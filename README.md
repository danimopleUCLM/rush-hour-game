# 🚗 Rush Hour

Motor de juego y solucionador automático para el clásico puzzle de deslizamiento de bloques **Rush Hour**, implementado en Python puro (sin dependencias externas).

**Autor:** Daniel Moreno Pleite

---

## 📖 Descripción del juego

Rush Hour es un rompecabezas de lógica que se juega sobre un tablero cuadriculado de **6x6**. Sobre él se colocan varios vehículos de distinto tamaño (2 o 3 casillas), cada uno orientado en horizontal o en vertical, sin poder rotarlo ni cambiar su orientación durante la partida.

El objetivo es sacar el **coche rojo** del atasco: este vehículo siempre se sitúa en la tercera fila del tablero (fila con índice `2`) y en orientación horizontal, y para ganar debe llegar hasta la salida, situada en el extremo derecho de esa misma fila.

Para conseguirlo, el jugador (o el algoritmo de búsqueda) va deslizando el resto de vehículos hacia adelante o hacia atrás — siempre en línea recta, según su orientación — despejando el camino del coche rojo hasta liberarlo por la salida.

## 🧩 Representación del tablero

El tablero se codifica como una **cadena de 36 caracteres**, resultado de "aplanar" la cuadrícula 6x6 fila a fila (el carácter en la posición `fila * 6 + columna`):

```
Índices de la cadena (fila, columna):

 0  1  2  3  4  5     fila 0
 6  7  8  9 10 11     fila 1
12 13 14 15 16 17     fila 2   <- fila de salida (el hueco 17 es la meta)
18 19 20 21 22 23     fila 3
24 25 26 27 28 29     fila 4
30 31 32 33 34 35     fila 5
```

- `'o'` representa una celda vacía.
- Cada vehículo se representa con una **letra mayúscula** (`A`-`Z`); todas las celdas que ocupa comparten la misma letra.
- `'A'` es siempre el coche rojo: debe estar en horizontal y situado en la fila 2.
- El resto de vehículos pueden ser horizontales o verticales, y miden 2 o 3 casillas (siempre en línea recta y contiguas, sin huecos).
- El estado es objetivo (nivel resuelto) cuando la celda de índice `17` (fila 2, columna 5) contiene `'A'`.

Ejemplo de cadena válida:

```
oooooooooBooAAoBoooooooooooooooooooo
```

Que representa el tablero:

```
o o o o o o
o o o B o o
A A o B o o
o o o o o o
o o o o o o
o o o o o o
```

## 🔍 Estrategias de búsqueda implementadas

El solucionador (`solver.py`) implementa un motor de búsqueda genérico sobre árbol de estados, con las siguientes estrategias seleccionables:

| Estrategia | Flag `--strategy` | Descripción |
|---|---|---|
| Anchura | `BFS` | Expande por niveles; ordena la frontera por profundidad. |
| Profundidad | `DFS` | Expande primero la rama más profunda; admite límite opcional con `--depth`. |
| Coste uniforme | `UC` (o `UCS`) | Ordena la frontera por coste acumulado (`g`) desde la raíz. |
| Voraz (Greedy Best-First) | `GBF` | Ordena solo por heurística (`h`), sin tener en cuenta el coste acumulado. |
| A* | `ASTAR` | Ordena por `f = g + h` (coste acumulado + heurística). |

Para las estrategias informadas (`GBF` y `ASTAR`) se puede elegir el tipo de heurística con `--heuristic`:

| Valor | Heurística |
|---|---|
| `0` | Distancia (nº de casillas) entre el frente del coche rojo y la salida. |
| `1` | Nº de vehículos distintos que bloquean el camino del coche rojo hasta la salida. |
| `2` | Combinación lineal: suma de las heurísticas `0` y `1`. |

La frontera se implementa con un **heap de prioridad** (`heapq`), y cada estado visitado se controla mediante una tabla de estados cerrados (*closed list*) para evitar reexpandir nodos ya explorados de forma redundante.

## 📂 Estructura del proyecto

```
├── rushhour.py     # Punto de entrada (CLI): procesa los argumentos y llama al resto de módulos
├── consultas.py    # Validación de niveles y consultas sobre el tablero (question)
├── succesors.py    # Comprobación de objetivo, generación de sucesores y aplicación de movimientos
└── solver.py        # Motor de búsqueda: Nodo, Frontera, Estadísticas y algoritmo BFS/DFS/UC/GBF/A*
```

| Archivo | Responsabilidad |
|---|---|
| `rushhour.py` | Parsea los argumentos de terminal y despacha la acción (`verify`, `question`, `successors`, `solver`). |
| `consultas.py` | Obtiene las posiciones de los vehículos, valida que un nivel sea correcto y resuelve las consultas de `question` (`--whereis`, `--size`, `--what`, `--howmany`). |
| `succesors.py` | Comprueba si un estado es objetivo, genera todos los movimientos posibles desde un estado (`generar_sucesores`) y aplica una secuencia de movimientos concreta (`aplicar_movimientos`, usado por `--move`). |
| `solver.py` | Define el nodo de búsqueda, la frontera (cola de prioridad), las estadísticas de ejecución y la función `buscar()` que implementa las 5 estrategias de búsqueda. |

## ⚙️ Requisitos

- Python 3.8 o superior.
- No requiere ninguna librería externa (solo módulos de la librería estándar: `sys`, `time`, `heapq`, `typing`).

## 🚀 Uso

Sintaxis general:

```bash
python3 rushhour.py <acción> -s <cadena_tablero> [opciones]
```

Donde `<acción>` es una de: `verify`, `question`, `successors` o `solver`.

> 💡 En todos los ejemplos siguientes se usa como tablero de prueba:
> `oooooooooBooAAoBoooooooooooooooooooo`

### 1. `verify` — Validar un nivel

```bash
python3 rushhour.py verify -s oooooooooBooAAoBoooooooooooooooooooo
```

Devuelve un código numérico:

| Código | Significado |
|---|---|
| `0` | Nivel válido |
| `1` | La cadena no mide 36 caracteres |
| `2` | Contiene caracteres no permitidos (solo se admiten `o` y `A`-`Z`) |
| `3` | No existe el coche rojo (`A`) |
| `4` | El coche rojo no está en la fila de salida (fila 2) |
| `5` | El coche rojo no está en horizontal |
| `6` | Algún vehículo tiene una longitud inválida (debe medir 2 o 3) |
| `7` | Algún vehículo no forma una línea recta y contigua |

### 2. `question` — Consultar el estado del tablero

```bash
python3 rushhour.py question -s <cadena> [opción]
```

| Opción | Ejemplo | Resultado |
|---|---|---|
| `--whereis <vehiculo>` | `--whereis B` | `(1,3)(2,3)` — posiciones (fila,columna) del vehículo |
| `--size <vehiculo>` | `--size B` | `2` — longitud del vehículo |
| `--what <fila,columna>` | `--what 2,3` | `B` — contenido de esa celda |
| `--howmany` | `--howmany` | `2` — número de vehículos en el tablero |
| `--goal` | `--goal` | `TRUE` / `FALSE` — si el estado actual es el objetivo |
| `--move <acc1,acc2,...>` | `--move B+1,A+4` | Cadena resultante tras aplicar esos movimientos |

El formato de cada movimiento en `--move` es `<vehículo><dirección><pasos>` (por ejemplo `A+4` o `B-1`):
- Para vehículos **horizontales**: `+` mueve a la derecha, `-` mueve a la izquierda.
- Para vehículos **verticales**: `+` mueve hacia arriba, `-` mueve hacia abajo.

Ejemplo real:

```bash
$ python3 rushhour.py question -s oooooooooBooAAoBoooooooooooooooooooo --move B+1,A+4
oooBoooooBooooooAAoooooooooooooooooo
```

### 3. `successors` — Generar todos los movimientos posibles

```bash
python3 rushhour.py successors -s oooooooooBooAAoBoooooooooooooooooooo
```

Imprime una línea por cada sucesor con el formato `[acción,estado,coste]`:

```
[A+1,oooooooooBoooAABoooooooooooooooooooo,5]
[B+1,oooBoooooBooAAoooooooooooooooooooooo,5]
[B-1,ooooooooooooAAoBoooooBoooooooooooooo,5]
[B-2,ooooooooooooAAoooooooBoooooBoooooooo,4]
[B-3,ooooooooooooAAoooooooooooooBoooooBoo,3]
```

> El coste de cada movimiento se calcula como `6 - pasos`: desplazamientos más largos son proporcionalmente más "baratos".

### 4. `solver` — Resolver el nivel

```bash
python3 rushhour.py solver -s <cadena> --strategy <BFS|DFS|UC|GBF|ASTAR> [--depth N] [--heuristic 0|1|2] [--stats]
```

| Parámetro | Obligatorio | Descripción |
|---|---|---|
| `--strategy` | Sí | Algoritmo de búsqueda a utilizar. |
| `--depth` | No | Límite de profundidad (solo tiene efecto en `DFS`). |
| `--heuristic` | No | Tipo de heurística (`0`, `1` o `2`) para `GBF`/`ASTAR`. Por defecto `0`. |
| `--stats` | No | Si se indica, muestra estadísticas de la búsqueda al final. |

Cada línea del camino solución se imprime con el formato:
`[id, id_padre, acción, estado, coste_acumulado, profundidad, heurística, valor]`

Ejemplo con BFS:

```bash
$ python3 rushhour.py solver -s oooooooooBooAAoBoooooooooooooooooooo --strategy BFS --stats
[0,none,___,oooooooooBooAAoBoooooooooooooooooooo,0,0,0,0]
[2,0,B+1,oooBoooooBooAAoooooooooooooooooooooo,5,1,0,1]
[14,2,A+4,oooBoooooBooooooAAoooooooooooooooooo,7,2,0,2]
ET: 491
TN: 77
EN: 12
CN: 2
DF: 3
```

Ejemplo con A* y heurística combinada (`--heuristic 2`):

```bash
$ python3 rushhour.py solver -s oooooooooBooAAoBoooooooooooooooooooo --strategy ASTAR --heuristic 2 --stats
[0,none,___,oooooooooBooAAoBoooooooooooooooooooo,0,0,5,5]
[5,0,B-3,ooooooooooooAAoooooooooooooBoooooBoo,3,1,4,7]
[9,5,A+4,ooooooooooooooooAAoooooooooBoooooBoo,5,2,0,5]
ET: 102
TN: 14
EN: 2
CN: 0
DF: 2
```

Nótese cómo A* con heurística combinada encuentra una solución alternativa (moviendo antes `B` tres pasos hacia abajo) explorando muchos menos nodos (`TN`, `EN`) que BFS.

#### Estadísticas mostradas con `--stats`

| Sigla | Significado |
|---|---|
| `ET` | Tiempo total de ejecución de la búsqueda, en microsegundos. |
| `TN` | Número total de nodos generados. |
| `EN` | Número de nodos expandidos. |
| `CN` | Número de nodos podados / descartados (por límite de profundidad o por estar ya cerrados). |
| `DF` | Profundidad máxima alcanzada durante la búsqueda. |

## 📝 Licencia

Este proyecto se distribuye bajo licencia **GPL-3.0**. Consulta el archivo [LICENSE](LICENSE) para más detalles.
