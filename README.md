# Proyecto de grafos

Sistema de defensa para el corredor estratégico «La derrota del dictador
General P. Tardo». La aplicación simula la defensa de un corredor sobre dos
grafos que comparten el mismo plano: una red elevada (GE), por la que se
mueven las fuerzas humanas, y un laberinto (GM), por el que avanza el convoy
enemigo. Usa estructuras de datos propias, algoritmos de caminos, un reloj
lógico de eventos y una interfaz gráfica para mostrar la simulación.

| | |
| --- | --- |
| **Integrantes** | Jaider León Díaz · Joaquín Esteban Hoyos |
| **Presentado a** | Jeferson Arango López |
| **Asignatura** | Estructuras de datos |
| **Tecnologías** | Python, FastAPI, Pydantic · React, TypeScript, Vite, Tailwind CSS |
| **Ramas** | `develop` es la principal; `joaquin` y `jaider` se integran en ella; `main` queda en desuso |

## Documentación

| Documento | Contenido |
| --- | --- |
| [manual-usuario.pdf](./manual-usuario.pdf) | Requisitos, instalación, ejecución del backend y del frontend, pruebas, uso de cada vista paso a paso, reglas del juego, creación de escenarios y solución de problemas. |
| [manual-tecnico.pdf](./manual-tecnico.pdf) | Arquitectura, modelo de grafos, invariantes, estructuras auxiliares, algoritmos y complejidad, simulación, API, escenarios, pruebas, decisiones de diseño y autoría. |
| [ProyectoGrafos.pdf](./ProyectoGrafos.pdf) | Enunciado del proyecto. |

Las fuentes de los manuales están en `docs/` (HTML con estilo compartido en
`docs/manual.css`, generados con `docs/generar-pdf.mjs`).

## Organización del repositorio

```text
Proyecto-grafos/
├── README.md
├── ProyectoGrafos.pdf          # enunciado
├── manual-tecnico.pdf
├── manual-usuario.pdf
├── docs/                       # fuentes de los manuales y generador de PDF
├── scenarios/                  # escenarios JSON de ejemplo (mínimo, completo, oleadas)
├── backend/
│   ├── main.py                 # aplicación FastAPI y registro de rutas
│   ├── requirements.txt
│   ├── controllers/            # rutas HTTP y traducción de errores (error_handler.py)
│   ├── service/                # fachadas de casos de uso
│   │   ├── graph/              # GraphService: consultas y recorridos de GE y GM
│   │   ├── elevated_graph/     # ElevatedGraphService: operaciones solo de GE (árbol, plan de torres)
│   │   ├── scenario/           # ScenarioService: carga y validación del escenario
│   │   └── simulation/         # SimulationService: partida, compras y órdenes
│   ├── domain/                 # Scenario, ScenarioSummary, GraphKind y errores
│   ├── repository/             # escenario y simulación en memoria
│   ├── schemas/                # schemas Pydantic, uno por cosa
│   ├── core/                   # estructuras de datos y lógica de la simulación
│   ├── utils/                  # validadores numéricos y de enums, geometría, tolerancias
│   └── tests/                  # pruebas unittest; support.py reúne los helpers compartidos
└── frontend/
    └── src/
        ├── pages/              # composición de vistas
        ├── components/         # forms, graph, simulation, towers, tree, ui, workspaces
        ├── hooks/              # estado remoto y acciones (useSimulation, useSoldierSelection…)
        ├── presentation/       # adaptadores puros: escenas, catálogos, formateadores, bitácora
        ├── services/           # llamadas HTTP y errorMessage
        └── types/              # contratos que reflejan los schemas del backend
```

### Núcleo (`backend/core/`)

Cada estructura completa vive en su propia carpeta, con su clase principal,
sus clases auxiliares y una carpeta `funciones/` con la lógica compleja (la
clase solo la llama). Las estructuras con variantes se separan en
`<nombre>Common/`, `GE/` y `GM/`.

```text
core/
├── vertice/        verticeCommon/ (VertexMain) · GE/ (VertexGE, PositionType) · GM/ (VertexGM, MazeVertexRole)
├── arista/         aristaCommon/ (EdgeMain) · GE/ (EdgeGE, ConnectionType, TravelMode) · GM/ (EdgeGM)
├── grafo/          grafoCommon/ (Graph, PathResult, errores; BFS, DFS, run_dijkstra)
│                   GE/ (GraphGE) · GM/ (GraphGM, fastest_route) · MST/ (SpanningTree, TreeEdge, minimum_spanning_tree)
├── tropa/          Soldier, SoldierType, SoldierStats, SoldierStatus, TargetingMode, catálogo y costos
├── torre/          Tower, TowerSettings, DepartureReservations, errores
│                   planificacion/ (TowerPlan, SelectedTower, PlanningMode, select_towers)
├── convoy/         Convoy, ConvoyStatus, EnemyUnit, EnemyType, EnemyStats, ENEMY_CATALOG
├── oleada/         WaveRules, wave_composition, build_wave_convoy
├── combate/        AttackEvent, CombatReport, resolve_combat_tick, select_targets, effective_range
├── navegacion/     NavigationDecision, danger_rate, corridor_danger, build_danger_weights, choose_next_corridor
├── presupuesto/    Budget, InsufficientBudgetError
├── movimiento/     Leg (tramo con salida y llegada; lo usan Trip, Convoy y Helicopter)
├── traslado/       Trip, TripStep, TripPurpose, TripStatus, TransportRequest, TRANSPORT_CAPACITY
├── ingeniero/      Engineer, EngineerStatus
├── reparacion/     RepairBoard, RepairJob, RepairStatus, RepairSettings
├── helicoptero/    Helicopter, HelicopterStatus, Fleet, HelicopterSettings
├── vuelo/          Flight, FlightPlan, FlightStop, FlightStatus, FLIGHT_CAPACITY
├── simulacion/     Simulation, SimulationStatus, LogicalClock, EventKind, ScheduledEvent, CombatSchedule,
│                   IdSequence, SimulationLog, LogEntry, LogKind
└── estructurasAux/ heap/ (MinHeap) · linked_list/ (Node, LinkedList) · queue/ · stack/ · registry/
```

### Responsabilidades por capa

- `controllers/`: reciben las peticiones HTTP y transforman las respuestas;
  `error_handler.py` traduce cada error de dominio a su código HTTP con una tabla.
- `service/`: cada servicio tiene su carpeta con la fachada `<servicio>.py`
  (sin lógica) y `funciones/` (un archivo por función).
- `domain/`: entidades de aplicación (escenario, resumen) y sus errores.
- `repository/`: guarda el escenario y la simulación; los servicios lo reciben
  por constructor.
- `schemas/`: entradas y respuestas Pydantic, un archivo por cosa. Solo validan
  la forma del JSON; las reglas las aplican las clases del core.
- `core/`: estructuras de datos propias y lógica de la simulación.
- `utils/`: funciones reutilizables que no son estructuras de datos.
- `frontend/src/`: `services/` hace las llamadas HTTP, `hooks/` mantiene el
  estado, `presentation/` traduce los datos a modelos de vista y
  `components/` solo presenta.

## API

| Método | Ruta | Función |
| --- | --- | --- |
| `POST` | `/api/scenarios/load` | Valida, construye y guarda un escenario JSON |
| `GET` | `/api/scenarios/current` | Resumen del escenario cargado |
| `GET` | `/api/graphs/{ge\|gm}/vertices` | Lista los vértices del grafo |
| `GET` | `/api/graphs/{ge\|gm}/vertices/{vertex_id}` | Consulta un vértice |
| `GET` | `/api/graphs/{ge\|gm}/vertices/{vertex_id}/neighbors` | Lista los vecinos |
| `GET` | `/api/graphs/{ge\|gm}/edges` | Lista las aristas |
| `GET` | `/api/graphs/{ge\|gm}/traversals/breadth-first?start={id}` | BFS |
| `GET` | `/api/graphs/{ge\|gm}/traversals/depth-first?start={id}` | DFS |
| `GET` | `/api/graphs/ge/spanning-tree?mode={foot\|moto}` | Árbol de expansión mínima desde la base (`foot` por defecto) |
| `GET` | `/api/graphs/ge/tower-plan` | Torres sugeridas, corredores vigilados, cobertura y árbol |
| `POST` | `/api/simulation` | Crea o reinicia la partida desde el escenario cargado |
| `GET` | `/api/simulation` | Estado de la partida: tiempo, resultado, presupuesto, convoy, torres, soldados, traslados, helicópteros, vuelos, puentes y bitácora |
| `POST` | `/api/simulation/towers` | Construye una torre en `{vertex_id}` |
| `POST` | `/api/simulation/soldiers` | Compra un soldado `{soldier_type}` |
| `POST` | `/api/simulation/engineers` | Compra un ingeniero |
| `POST` | `/api/simulation/helicopters` | Compra un helicóptero |
| `POST` | `/api/simulation/transports` | Traslado terrestre `{origin_id, destination_id, mode, soldier_ids}` |
| `POST` | `/api/simulation/flights` | Vuelo `{helicopter_id, origin_id, destination_id, soldier_ids}` |
| `POST` | `/api/simulation/start` | Inicia el reloj lógico |
| `POST` | `/api/simulation/advance` | Avanza `{seconds}` segundos lógicos (0 < s ≤ 60); devuelve lo ocurrido en `new_log` |

Las compras y órdenes también devuelven en `new_log` las entradas de bitácora
que produjeron. La documentación interactiva está en `/docs` del backend.

**Códigos de error.** El cuerpo trae el motivo en `detail` y un rechazo nunca
cambia el estado.

| Código | Causa |
| --- | --- |
| `404` | Vértice inexistente |
| `422` | JSON inválido, por forma (Pydantic) o por reglas del dominio |
| `409` | Operación no permitida en el estado actual: sin escenario o sin partida, partida terminada, presupuesto insuficiente, capacidad de torre, posición de torre inválida, límite de helicópteros, traslado o vuelo rechazado |

## Formato del escenario JSON

La forma la validan los schemas de `backend/schemas/` (todos con
`extra="forbid"`: un campo desconocido es un error) y las reglas del dominio
las aplican las clases del core al construir los grafos. Cualquier fallo
responde **422** con el elemento que lo causó (por ejemplo `GE edge e06: ...`).
Cada archivo de `scenarios/` se carga en `backend/tests/test_scenario_files.py`,
así que un escenario roto hace fallar la suite.

**Raíz**

| Campo | Tipo | Obligatorio | Regla |
| --- | --- | --- | --- |
| `name` | texto | sí | al menos 1 carácter |
| `ge` | objeto `{vertices, edges}` | sí | grafo elevado |
| `gm` | objeto `{vertices, edges}` | sí | laberinto |
| `base_id` | texto | sí | el vértice `base` de GE |
| `entry_id` | texto | sí | el vértice `entry` de GM |
| `exit_id` | texto | sí | el vértice `exit` de GM |
| `parameters` | objeto | no | si falta, todos los valores por defecto |

**`ge.vertices[]`**

| Campo | Tipo | Obligatorio | Regla |
| --- | --- | --- | --- |
| `id` | texto | sí | no vacío, único en GE |
| `x`, `y` | número | sí | positivos y finitos |
| `position_type` | `base` \| `tower_candidate` \| `transit` \| `heliport` | sí | exactamente una `base` |
| `surveillance_radius` | número | solo en `tower_candidate` | R_V > 0; prohibido en otros tipos |
| `height` | número | no (solo `tower_candidate`) | z ≥ 0, 0 por defecto |

**`ge.edges[]`** (no dirigidas)

| Campo | Tipo | Obligatorio | Regla |
| --- | --- | --- | --- |
| `id` | texto | sí | no vacío, único en GE |
| `v1`, `v2` | texto | sí | vértices existentes y distintos |
| `connection_type` | `path` \| `bridge` | sí | — |
| `foot_time`, `moto_time` | número o `null` | al menos uno | > 0; `null` = ese medio no puede usarla |
| `max_resistance` | entero | solo en `bridge` | > 0; prohibido en `path` |
| `current_resistance` | entero | no | 0 < actual ≤ máxima; por defecto la máxima |
| `enabled` | booleano | no | `true` por defecto |

**`gm.vertices[]`** y **`gm.edges[]`**

| Campo | Tipo | Obligatorio | Regla |
| --- | --- | --- | --- |
| `vertices[].id` | texto | sí | no vacío, único en GM |
| `vertices[].x`, `vertices[].y` | número | sí | finitos |
| `vertices[].role` | `normal` \| `entry` \| `exit` | no (`normal`) | exactamente una `entry` y una `exit` distintas |
| `edges[].id` | texto | sí | no vacío, único en GM |
| `edges[].v1`, `edges[].v2` | texto | sí | vértices existentes y distintos |
| `edges[].length` | número | sí | l(e) > 0 |
| `edges[].speed` | número | sí | v(e) > 0; tiempo t(e) = l(e) / v(e) |

**`parameters`** (los valores por defecto viven solo en `backend/schemas/parameters_schema.py`)

| Campo | Tipo | Por defecto | Regla |
| --- | --- | --- | --- |
| `tower_limit` | entero | 3 | K > 0, máximo de torres construibles |
| `tower_cost` | entero | 200 | ≥ 0, precio de cada torre |
| `reference_time` | número | 1 | D0 > 0 |
| `danger_alpha` | número | 0 | α ≥ 0, peso del peligro en la ruta del convoy |
| `height_beta` | número | 0 | β ≥ 0, aumento del alcance por altura |
| `initial_budget` | entero | 0 | ≥ 0 |
| `infantry_cost`, `sniper_cost`, `artillery_cost` | entero | 100, 300, 500 | ≥ 0 |
| `engineer_cost` | entero | 100 | ≥ 0 |
| `bridge_rebuild_time` | número | 10 | ≥ 0 segundos de trabajo |
| `bridge_rebuild_people` | entero | 2 | N > 0 ingenieros por reparación |
| `helicopter_count` | entero | 1 | > 0 helicópteros comprables |
| `helicopter_speed` | número | 10 | > 0 unidades por segundo |
| `helicopter_purchase_cost` | entero | 100 | ≥ 0 |
| `helicopter_cost` | entero | 100 | ≥ 0 por operación de vuelo |
| `helicopter_max_uses` | entero | 3 | > 0 operaciones por helicóptero |
| `time_limit` | número | 300 | > 0 segundos de resistencia |
| `combat_interval` | número | 0,1 | > 0 segundos entre actualizaciones de combate |
| `wave_initial_robots` | entero | 5 | > 0 robots de la oleada 1 |
| `wave_robot_increment` | entero | 5 | ≥ 0 robots extra por oleada |
| `wave_truck_every`, `wave_truck_count` | entero | 2, 2 | cada `every` > 0 oleadas se suman `count` ≥ 0 camiones |
| `wave_tank_every`, `wave_tank_count` | entero | 3, 2 | cada `every` > 0 oleadas se suman `count` ≥ 0 tanques |

La oleada n trae `wave_initial_robots + wave_robot_increment·(n−1)` robots,
`wave_truck_count·⌊n / wave_truck_every⌋` camiones y
`wave_tank_count·⌊n / wave_tank_every⌋` tanques.

**Orden de validación:** forma del JSON (Pydantic) → construcción de GE
(vértices, aristas, una base) → construcción de GM (vértices, corredores,
entrada, salida y ruta entre ellas) → referencias `base_id`, `entry_id` y
`exit_id`. El primer error corta la carga y se conserva el escenario anterior.

**Invariantes:**

- Identificadores no vacíos y únicos dentro de cada grafo (vértices y aristas).
- GE tiene exactamente una base; GM exactamente una entrada y una salida distintas.
- `base_id`, `entry_id` y `exit_id` apuntan a esos vértices.
- Las aristas unen vértices existentes y no forman bucles.
- Coordenadas GE positivas y finitas; coordenadas GM finitas.
- Cada arista GE permite al menos un medio; tiempos, longitudes y velocidades son positivos.
- Los puentes requieren `max_resistance`; los caminos no admiten resistencia;
  la resistencia actual no supera la máxima.
- Solo los candidatos a torre llevan `surveillance_radius` (obligatorio) y `height`.
- GM contiene una ruta entre la entrada y la salida.

## Convenciones para continuar

Las reglas completas están en `CLAUDE.md`: arquitectura limpia y SOLID, una
responsabilidad por clase, fachadas con `funciones/`, un schema por cosa,
toda clase y función documentada y sin código duplicado.

### Backend

1. Añadir un schema por cosa en `backend/schemas/` (importando los de sus partes).
2. Poner cada clase del core en la carpeta de su entidad: `<entidad>Common/` si
   sirve para ambos grafos, `GE/` o `GM/` si es exclusiva de uno. La lógica
   compleja va en la `funciones/` de esa misma carpeta y la clase solo la llama.
3. Coordinar el caso de uso en `backend/service/<servicio>/funciones/` y
   exponerlo desde la fachada `backend/service/<servicio>/<servicio>.py`.
4. Exponer rutas pequeñas en `backend/controllers/` y registrarlas en `backend/main.py`.
5. Mapear los errores nuevos en `backend/controllers/error_handler.py`.
6. Añadir pruebas en `backend/tests/`.

### Frontend

1. Añadir contratos TypeScript en `frontend/src/types/`.
2. Añadir llamadas HTTP en `frontend/src/services/`.
3. Mantener el estado compartido en `frontend/src/hooks/`.
4. Traducir datos a modelos de vista en `frontend/src/presentation/`.
5. Crear componentes pequeños en `frontend/src/components/`.
6. Usar las páginas solo para componer vistas.
