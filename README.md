# Proyecto de grafos

## Presentación

**Proyecto:** Sistema de defensa para el corredor estratégico “La derrota del
dictador General P. Tardo”.

Esta aplicación permite simular la defensa de un corredor mediante dos redes
de movimiento: una red elevada utilizada por las fuerzas humanas y un laberinto
por el que avanza el convoy enemigo. Utiliza grafos, estructuras propias,
algoritmos de caminos, planificación defensiva y una interfaz gráfica para
mostrar el estado de la simulación.

**Integrantes**

- Jaider León Diaz
- Joaquin Hoyos

**Presentado a:** Jeferson Arango Lopez

**Tecnologías:** Python, FastAPI, Pydantic, React, TypeScript, Vite, D3.js y
Tailwind CSS.

## Estado actual

### Completado

- [x] Backend ejecutable con FastAPI.
- [x] Frontend ejecutable con React, TypeScript y Vite.
- [x] Creación y consulta de vértices.
- [x] Creación y consulta de aristas dirigidas con peso.
- [x] Visualización y selección de vértices.
- [x] Recorridos BFS y DFS.
- [x] Entidades base de vértices y aristas GE/GM.
- [x] Validación centralizada de valores numéricos e identificadores.
- [x] Carga y validación inicial de escenarios JSON.
- [x] Cálculo del menor tiempo entre entrada y salida de GM.
- [x] Interfaz moderna del centro de operaciones.
- [x] Cabecera, tarjetas métricas y controles visuales reutilizables.
- [x] Favicon personalizado de SismoLab AVL.

### Pendiente

- [x] Integrar el escenario cargado con las estructuras visuales GE/GM.
- [x] Construir el árbol de expansión mínima.
- [x] Seleccionar torres por cobertura y costo.
- [x] Implementar soldados, convoy y unidades enemigas.
- [x] Implementar combate y cálculo de peligro.
- [x] Implementar navegación reactiva.
- [x] Implementar puentes dinámicos y reconstrucción con ingenieros (punto 8).
- [x] Implementar transporte terrestre (punto 7).
- [x] Implementar transporte aéreo y distribución de excedentes (punto 9).
- [x] Implementar compra con presupuesto, reservas de torres y reloj lógico.
- [x] Reservar y cobrar el costo de cada operación aérea (punto 9).
- [x] Implementar condiciones de finalización.
- [ ] Añadir dos escenarios JSON documentados.
- [ ] Añadir manual técnico y manual de usuario.

## Inicio rápido

Abrir dos terminales desde la carpeta raíz del proyecto.

### 1. Ejecutar el backend

```powershell
python -m venv backend\venv
.\backend\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\backend\venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

API: <http://127.0.0.1:8000>

Documentación: <http://127.0.0.1:8000/docs>

### 2. Ejecutar el frontend

```powershell
cd frontend
npm ci
npm run dev
```

Interfaz: normalmente <http://localhost:5173>

Vite redirige las rutas `/api` al backend en el puerto `8000`.

### Resolver el puerto ocupado

`WinError 10013` significa que otra aplicación impide abrir el socket. Para
verificar qué proceso utiliza el puerto `8000`:

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen
```

Si el proceso corresponde a una ejecución anterior de Uvicorn, detenerlo
por su PID:

```powershell
Stop-Process -Id <PID> -Force
```

Después ejecutar una sola vez:

```powershell
.\backend\venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

No repetir el comando de Uvicorn en varias terminales mientras la aplicación
ya se encuentre escuchando en el puerto `8000`.

## Comandos de desarrollo

### Frontend

```powershell
cd frontend
npm run build
npm run lint
npm run preview
```

### Backend

Desde la raíz:

```powershell
python -m unittest discover -s backend/tests -p "test_*.py" -v
```

## Organización del repositorio

```text
Proyecto-grafos/
├── ProyectoGrafos.pdf
├── README.md
├── scenarios/
│   ├── ejemplo-minimo.json     # muestra mínima (2 vértices por grafo)
│   └── ejemplo-completo.json   # escenario real: puentes, helipuertos, ramas en GM, K=4
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── controllers/
│   │   ├── error_handler.py
│   │   ├── graph_controller.py
│   │   └── scenario_controller.py
│   ├── domain/                 # Scenario, ScenarioSummary, GraphKind, errores
│   ├── repository/             # escenario cargado en memoria
│   ├── schemas/                # un schema por cosa (vertex_ge, edge_gm, graph_ge, scenario...)
│   ├── service/
│   │   ├── elevated_graph/
│   │   │   ├── elevated_graph.py  # fachada ElevatedGraphService (operaciones solo de GE)
│   │   │   └── funciones/
│   │   ├── graph/
│   │   │   ├── graph.py        # fachada GraphService
│   │   │   └── funciones/      # un archivo por función
│   │   └── scenario/
│   │       ├── scenario.py     # fachada ScenarioService
│   │       └── funciones/      # un archivo por función
│   ├── core/                   # cada entidad: Common + GE + GM; lógica compleja en funciones/
│   │   ├── vertice/
│   │   │   ├── verticeCommon/  # VertexMain
│   │   │   ├── GE/             # VertexGE, PositionType
│   │   │   │   └── funciones/  # validate_tower_data
│   │   │   └── GM/             # VertexGM, MazeVertexRole
│   │   ├── arista/
│   │   │   ├── aristaCommon/   # EdgeMain
│   │   │   ├── GE/             # EdgeGE, ConnectionType, TravelMode
│   │   │   │   └── funciones/  # validate_bridge_resistance, select_ge_weight (medio → tiempo),
│   │   │                   # apply_crossing_wear (desgaste de puentes en moto)
│   │   │   └── GM/             # EdgeGM
│   │   ├── grafo/
│   │   │   ├── grafoCommon/    # Graph (solo delega), graph_errors, PathResult
│   │   │   │   └── funciones/  # add_vertex/edge, BFS, DFS, run_dijkstra (único Dijkstra),
│   │   │   │                   # shortest_path, follow_previous, find_unique_vertex...
│   │   │   ├── GE/             # GraphGE (delega en MST y torre/planificacion)
│   │   │   │   └── funciones/  # find_base
│   │   │   ├── GM/             # GraphGM
│   │   │   │   └── funciones/  # find_entry, find_exit, fastest_route
│   │   │   └── MST/            # SpanningTree, TreeEdge
│   │   │       └── funciones/  # minimum_spanning_tree (Prim)
│   │   ├── tropa/              # Soldier, SoldierType, SoldierStats, SoldierStatus,
│   │   │   │                   # TargetingMode, SOLDIER_CATALOG (estadísticas fijas del punto 5)
│   │   │   └── funciones/      # can_attack
│   │   ├── torre/              # Tower (ocupantes + reservas, máx. 3), errores
│   │   │   ├── funciones/      # admit_soldier, build_towers (torres desde el plan)
│   │   │   └── planificacion/  # TowerPlan, SelectedTower
│   │   │       └── funciones/  # select_towers, tower_score, watched_corridors
│   │   ├── convoy/             # Convoy (formación: una posición y una ruta), ConvoyStatus,
│   │   │   │                   # EnemyUnit, EnemyType, EnemyStats, ENEMY_CATALOG (punto 6)
│   │   │   └── funciones/      # build_convoy_units (ids con ceros)
│   │   ├── presupuesto/        # Budget (disponible y reservado, nunca negativo), errores
│   │   ├── helicoptero/        # Helicopter, disponibilidad, velocidad, costo y usos
│   │   ├── vuelo/              # Flight, itinerario, planificación y validación aérea
│   │   ├── ingeniero/          # Engineer, EngineerStatus (cuadrillas de reparación, solo a pie)
│   │   ├── reparacion/         # RepairJob, RepairStatus, RepairSettings
│   │   │   └── funciones/      # choose_repair_site, next_repairable (cola FIFO), missing_engineers
│   │   ├── traslado/           # Trip (ruta pendiente en una cola; soldados o cuadrillas), TripPurpose,
│   │   │   │                   # TripStatus, TripStep, TransportRequest, TRANSPORT_CAPACITY, errores
│   │   │   └── funciones/      # validate_transport_request, find_ground_route, continue_trip
│   │   ├── simulacion/         # Simulation, LogicalClock (agenda sobre MinHeap), EventKind,
│   │   │   │                   # ScheduledEvent, SimulationStatus, LogEntry, LogKind, errores
│   │   │   └── funciones/      # start/advance_simulation, handle_combat_tick, handle_flight_arrival,
│   │   │                       # handle_troop_arrival, handle_convoy_arrival, handle_time_limit,
│   │   │                       # recruit_soldier, order_transport, retry_stalled_trips,
│   │   │                       # schedule_trip_arrival, arrive_* (según el propósito del viaje),
│   │   │                       # recruit_engineer, on_bridge_destroyed, dispatch_repairs,
│   │   │                       # start_repair_work, handle_bridge_rebuilt, send_crew_home,
│   │   │                       # finish_repair_job, order_flight, cancel_active_flights
│   │   ├── navegacion/         # NavigationDecision
│   │   │   └── funciones/      # danger_rate D(q), corridor_danger P(e), build_danger_weights w(e),
│   │   │                       # choose_next_corridor (anti-retroceso), plan_next_move
│   │   ├── combate/            # AttackEvent, CombatReport
│   │   │   └── funciones/      # resolve_combat_tick, select_targets, effective_range, is_in_range
│   │   └── estructurasAux/     # estructuras auxiliares propias
│   │       ├── heap/           # MinHeap (cola de prioridad)
│   │       ├── linked_list/    # Node, LinkedList (base de las estructuras FIFO)
│   │       ├── queue/          # cola FIFO O(1) sobre LinkedList (BFS, rutas, eventos)
│   │       └── stack/          # pila LIFO (DFS)
│   ├── utils/                  # funciones reutilizables (validadores numéricos, geometría, tolerancias)
│   └── tests/
└── frontend/
    └── src/
        ├── components/
        │   ├── forms/
        │   ├── graph/
        │   └── simulation/     # controles, transporte terrestre y vuelos
        ├── hooks/
        ├── pages/
        ├── services/
        └── types/
```

### Responsabilidades

- `controllers/`: recibe peticiones HTTP y transforma respuestas.
- `service/`: fachadas de casos de uso; cada servicio tiene su carpeta con
  `funciones/` (un archivo por función) y la fachada solo las llama.
- `domain/`: entidades de aplicación (escenario, resumen) y sus errores.
- `repository/`: guarda el escenario cargado; los servicios lo reciben por constructor.
- `schemas/`: entradas y respuestas Pydantic, un archivo por cosa. Solo validan
  la forma del JSON; las reglas las aplican las clases del core.
- `core/`: estructuras de datos propias. `vertice/`, `arista/` y `grafo/` tienen
  una carpeta común (`verticeCommon`, `aristaCommon`, `grafoCommon`) y una por grafo
  (`GE`, `GM`) con su clase principal, sus clases auxiliares y su `funciones/`.
  Cada estructura completa nueva (MST, tropa, torre, convoy, combate, navegacion, presupuesto,
  traslado, simulacion) tiene su
  propia carpeta con el mismo patrón; `estructurasAux/` guarda la cola, la pila,
  el heap y la lista enlazada.
- `utils/`: funciones reutilizables que no son estructuras de datos.
- `frontend/src/services/`: contiene las llamadas HTTP.
- `frontend/src/hooks/`: contiene estado y acciones reutilizables.
- `frontend/src/components/`: contiene presentación separada por responsabilidad.

## API actual

| Método | Ruta | Función |
| --- | --- | --- |
| `POST` | `/api/scenarios/load` | Valida, construye y guarda un escenario JSON |
| `GET` | `/api/scenarios/current` | Resumen del escenario cargado |
| `GET` | `/api/graphs/{ge\|gm}/vertices` | Lista vértices del grafo |
| `GET` | `/api/graphs/{ge\|gm}/vertices/{vertex_id}` | Consulta un vértice |
| `GET` | `/api/graphs/{ge\|gm}/vertices/{vertex_id}/neighbors` | Lista vecinos |
| `GET` | `/api/graphs/{ge\|gm}/edges` | Lista aristas |
| `GET` | `/api/graphs/{ge\|gm}/traversals/breadth-first?start={id}` | Ejecuta BFS |
| `GET` | `/api/graphs/{ge\|gm}/traversals/depth-first?start={id}` | Ejecuta DFS |
| `GET` | `/api/graphs/ge/spanning-tree?mode={foot\|moto}` | Árbol de expansión mínima T_E desde la base (Prim; `foot` por defecto) |
| `GET` | `/api/graphs/ge/tower-plan` | Selección iterativa de torres: torres elegidas, corredores vigilados, cobertura total y árbol |
| `POST` | `/api/simulation` | Crea o reinicia el enfrentamiento desde el escenario cargado (torres del plan, convoy del JSON, reloj en 0) |
| `GET` | `/api/simulation` | Estado actual: tiempo, resultado, presupuesto, convoy, torres, soldados, helicópteros, vuelos, traslados y bitácora (409 si no hay o si cambió el escenario) |
| `POST` | `/api/simulation/soldiers` | Compra `{soldier_type}` con el presupuesto; el soldado aparece en la base (409 si no alcanza) |
| `POST` | `/api/simulation/engineers` | Compra un ingeniero (costo `engineer_cost`); aparece en la base y entra a la cola automática de reparación de puentes |
| `POST` | `/api/simulation/transports` | Traslado terrestre `{origin_id, destination_id, mode, soldier_ids}`: a pie 1 soldado, en moto 1 o 2 (409 con el motivo si falla una comprobación; el estado no cambia) |
| `POST` | `/api/simulation/flights` | Vuelo `{helicopter_id, origin_id, destination_id, soldier_ids}`: hasta 4 soldados, reserva presupuesto y cupos, distribuye excedentes y regresa a la base |
| `POST` | `/api/simulation/start` | Inicia el reloj lógico |
| `POST` | `/api/simulation/advance` | Avanza `{seconds}` segundos lógicos (0 < s ≤ 60) y devuelve lo ocurrido en `new_log` |

Los grafos se construyen al cargar el escenario (ya no se crean vértices ni
aristas a mano). El escenario se conserva en memoria y se pierde al reiniciar
el backend; sin escenario cargado, las consultas de grafos responden 409.

## Formato inicial de escenario

El usuario selecciona el archivo desde la interfaz. El JSON no usa rutas fijas
en el servidor. Hay dos ejemplos:

- [scenarios/ejemplo-minimo.json](./scenarios/ejemplo-minimo.json): muestra mínima
  del formato, con un vértice y una arista de cada tipo esencial.
- [scenarios/ejemplo-completo.json](./scenarios/ejemplo-completo.json): escenario
  real con 15 posiciones y 20 conexiones en GE (puentes, uno ya desgastado;
  caminos solo a pie o solo en moto; dos helipuertos; un candidato aislado fuera
  del árbol) y 13 intersecciones con 18 corredores en GM (rama inferior rápida,
  rama superior y atajos). Con K = 4 la selección muestra un empate de S(p)
  resuelto por menor D_T y deja corredores sin vigilar.

Cada JSON de `scenarios/` se carga en `backend/tests/test_scenario_files.py`,
así que un escenario roto hace fallar la suite.

Campos principales:

- `name`: nombre del escenario.
- `ge.vertices`: posiciones humanas. Los `tower_candidate` llevan
  `surveillance_radius` (R_V, obligatorio) y `height` (z, opcional, 0 por defecto).
- `ge.edges`: caminos o puentes elevados.
- `gm.vertices`: intersecciones del laberinto.
- `gm.edges`: corredores del laberinto.
- `base_id`: identificador único de la base GE.
- `entry_id`: identificador único de entrada GM.
- `exit_id`: identificador único de salida GM.
- `parameters`: límites, costos de unidades y operaciones, peligro, presupuesto y tiempo.
- `parameters.infantry_cost`, `parameters.sniper_cost`, `parameters.artillery_cost`: precio por especialidad (entero >= 0).
- `parameters.engineer_cost`: precio por ingeniero (entero >= 0).
- `parameters.helicopter_count`: máximo de helicópteros comprables (entero > 0).
- `parameters.helicopter_speed`: velocidad en unidades de coordenadas por segundo (> 0).
- `parameters.helicopter_purchase_cost`: precio por helicóptero (entero >= 0).
- `parameters.helicopter_cost`: costo fijo entero por operación (>= 0).
- `parameters.helicopter_max_uses`: usos máximos por helicóptero (entero > 0).
- `convoy`: cantidades iniciales de tanques, camiones y robots.

### Transporte aéreo (punto 9)

- Se recogen de 1 a 4 soldados presentes en cualquier posición GE. La recogida queda bloqueada para otros traslados mientras el helicóptero se aproxima.
- La simulación inicia sin helicópteros. Se compran desde «Comprar unidades» hasta el límite configurado; la compra y el costo por vuelo son cargos independientes.
- Cada operación reserva el costo y los cupos de todas las torres asignadas al autorizarse. El costo se compromete al completar el vuelo o si la simulación termina antes.
- El helicóptero parte de la base, se desplaza vacío hasta la recogida y calcula cada tramo como distancia euclidiana / velocidad constante.
- En la torre elegida inicialmente descarga los soldados con cupo reservado. Los excedentes se asignan por cercanía desde la parada anterior; los empates se resuelven por identificador.
- Los soldados que no caben regresan a la base en la misma operación. Todos los tramos consumen un único uso.
- Autorizar el vuelo no inicia el reloj: si la simulación está en preparación, pulsa **Reproducir** para ver el despliegue. El marcador celeste del helicóptero muestra el número de vuelo y sus pasajeros; la duración visible depende de la velocidad configurada.
- Al terminar la simulación, los pasajeros ya recogidos regresan a la base, se liberan las reservas pendientes y el uso queda consumido. Si el helicóptero todavía iba vacío hacia la recogida, los soldados permanecen en su posición de origen.

Invariantes validadas actualmente:

- Identificadores únicos dentro de cada grafo.
- GE tiene exactamente una base.
- GM tiene exactamente una entrada y una salida distintas.
- Las aristas apuntan a vértices existentes.
- Las aristas no forman bucles de un vértice consigo mismo.
- Las coordenadas GE son positivas y finitas.
- Las coordenadas GM son finitas.
- Los puentes requieren resistencia máxima.
- Los caminos no pueden contener resistencia.
- Al menos un medio de transporte debe existir en cada arista GE.
- GM contiene una ruta entre entrada y salida.

## Convenciones para continuar

### Backend

1. Añadir un schema por cosa en `backend/schemas/` (importando los de sus partes).
2. Poner cada clase del core en la carpeta de su entidad: `<entidad>Common/` si
   sirve para ambos grafos, `GE/` o `GM/` si es exclusiva de uno. La lógica
   compleja va en la `funciones/` de esa misma carpeta y la clase solo la llama.
3. Coordinar el caso de uso en `backend/service/<servicio>/funciones/` y
   exponerlo desde la fachada `backend/service/<servicio>/<servicio>.py`.
4. Exponer rutas pequeñas en `backend/controllers/`.
5. Registrar la ruta en `backend/main.py`.
6. Añadir pruebas en `backend/tests/`.

### Frontend

1. Añadir contratos TypeScript en `frontend/src/types/`.
2. Añadir llamadas HTTP en `frontend/src/services/`.
3. Mantener estado compartido en `frontend/src/hooks/`.
4. Crear componentes pequeños en `frontend/src/components/`.
5. Usar páginas solamente para composición de vistas.

## Registro de cambios

Al completar una fase, actualizar esta sección con:

1. Fecha o número de fase.
2. Archivos añadidos o modificados.
3. Funcionalidad agregada.
4. Comandos utilizados para verificarla.

Ejemplo:

```text
Fase 1 - Carga de escenarios
- Añadido: backend/schemas/scenario_schemas.py
- Añadido: backend/domain/scenario.py
- Añadido: backend/service/scenario.py
- Añadido: backend/controllers/scenario_controller.py
- Añadido: frontend/src/components/forms/ScenarioLoader.tsx
- Verificado: python -m unittest discover -s backend/tests -p "test_*.py" -v
- Verificado: npm run build
- Verificado: npm run lint
```

### Fase 9 - Transporte aéreo y distribución

- Añadido: `backend/core/helicoptero/`, `backend/core/vuelo/` y sus validadores y planificador.
- Añadido: eventos de llegada, cancelación segura al finalizar y ruta `POST /api/simulation/flights`.
- Añadido: parámetros configurables de flota en ambos escenarios de ejemplo.
- Añadido: estado de helicópteros y vuelos en la API, formulario aéreo y marcador animado en el plano.
- Verificado: `python -m unittest backend.tests.test_flights -v`.
- Verificado: `python -m unittest discover -s backend/tests -p "test_*.py" -v`.
- Verificado: `npm run build` y `npm run lint` desde `frontend/`.
