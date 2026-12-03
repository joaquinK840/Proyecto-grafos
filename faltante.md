# Faltante del proyecto "La derrota del dictador General P. Tardo"

Checklist del enunciado (`ProyectoGrafos.pdf`), revisado punto por punto contra el código de la rama `joaquin` el 2026-12-03.

**Leyenda:**
- `[x]` cumplido y probado;
- `[~]` parcial o con una decisión por confirmar;
- `[ ]` falta.

## Resumen

| Punto del PDF | Estado |
|---|---|
| 1. Propósito y escenario | [x] |
| 2. Alcance y decisiones de diseño | [~] faltan justificaciones en el manual |
| 3. Representación de los grafos | [x] |
| 4. Planificación de torres (MST + selección) | [x] |
| 5. Unidades defensivas y combate | [x] |
| 6. Convoy, peligro y navegación reactiva | [x] |
| 7. Desplazamiento terrestre | [x] |
| 8. Puentes dinámicos | [x] (con la decisión de los ingenieros) |
| **9. Transporte aéreo y excedentes** | **[ ] no hay nada implementado** |
| 10. Presupuesto | [~] falta usar el reservado (depende del 9) |
| 11. Tiempo y consistencia | [~] faltan los vuelos dentro del reloj |
| 12. Persistencia y configuración (JSON) | [~] falta documentar el esquema completo |
| 13. Presentación gráfica | [~] **no usa Pygame**, y faltan indicadores y la consulta de rutas |
| 14. Entregables | [ ] manuales, reporte de IA, videos y commits |

---

## Punto 9: transporte aéreo y distribución de excedentes (falta completo)

### Decisiones abiertas (hay que definirlas antes de programar)
- [ ] **Cuántos helicópteros hay y dónde empiezan.** El PDF habla en plural ("los helicópteros"). Opciones: una lista en el JSON (`helicopters: [{id, speed, cost, max_uses}]`) o una cantidad con parámetros comunes. ¿Empiezan en la base o en un helipuerto?
- [ ] **Desde y hacia dónde vuelan.** El PDF dice "entre posiciones del grafo elevado", pero GE tiene vértices tipo `heliport` que hoy no se usan para nada. ¿Recoger y dejar solo en helipuertos, o en cualquier posición?
- [ ] **Cuándo se cobra.** Decidir si se reserva al autorizar y se cobra al despegar o al terminar, o si se cobra directo. `Budget.reserve`, `commit_reservation` y `release_reservation` ya existen y están probados.
- [ ] **Cuándo se reservan lugares en las torres.** El PDF pide que "las reservas de capacidad impedirán sobreocupaciones por vuelos simultáneos". Decidir si se reserva en la torre destino al autorizar y cuándo se reserva para los excedentes (¿al decidir cada tramo?).
- [ ] **Qué es una torre "habilitada"** para recibir excedentes: ¿cualquier torre construida con lugar libre?
- [ ] **Qué hace el helicóptero al terminar** la operación: ¿vuelve a la base o se queda donde terminó?
- [ ] **Estado de los soldados en vuelo:** ¿`IN_TRANSIT` o un estado nuevo `IN_FLIGHT`? En cualquier caso no atacan.

### Reglas del PDF que hay que implementar
- [ ] Como máximo **4 soldados** por vuelo.
- [ ] **Velocidad constante, costo fijo y número máximo de usos**, configurables en el JSON (parámetros nuevos en `parameters_schema.py` y en los dos escenarios).
- [ ] **Duración** = distancia euclidiana / velocidad (reutilizar `utils/geometry.euclidean_distance`).
- [ ] **Comprobaciones antes de autorizar**, todas antes de cambiar nada (igual que `validate_transport_request`):
  - helicóptero disponible (libre y con usos);
  - presupuesto suficiente;
  - soldados presentes en el punto de recogida;
  - posiciones válidas.
- [ ] **Al llegar a una torre,** desembarca tantos soldados como admita su capacidad libre, **contando las reservas**.
- [ ] **Excedentes:** se asignan uno tras otro a otras torres, en orden de **distancia euclidiana desde la posición actual del helicóptero**, con empate por id.
- [ ] **Si no se puede ubicar a todos,** los que sobran **regresan a la base**.
- [ ] **Una sola operación:** todos los tramos de distribución y el regreso **gastan un solo uso**.
- [ ] **Los puentes no afectan** los vuelos (no usan aristas).

### Implementación
- [ ] **`core/helicoptero/`:** `Helicopter` (id, velocidad, costo, usos restantes, estado y posición) y `FlightStatus`.
- [ ] **`core/vuelo/`:** `Flight` (la operación con sus tramos) y en `funciones/`:
  - `validate_flight_request`;
  - `plan_surplus_tower` (la siguiente torre por distancia);
  - `unload_at_tower`.
- [ ] **Reloj:** evento `FLIGHT_ARRIVAL` con `subject_id`, con su prioridad en `EventKind` y su fila en `advance_simulation`.
- [ ] **Bitácora:**
  - `LogKind`: vuelo autorizado, llegada, desembarco, excedente reasignado, regreso a la base y fin de la operación.
  - Frases en `presentation/simulationLog.ts` que digan **por qué** (capacidad y reservas, orden por distancia, empate).
- [ ] **API:** `POST /api/simulation/flights`; schemas `helicopter_state_schema` y `flight_state_schema`; el estado de la simulación con los helicópteros y los vuelos.
- [ ] **Frontend:**
  - panel "Transporte aéreo" (recogida, soldados hasta 4, destino, costo y usos restantes);
  - marcador del helicóptero que se mueve en línea recta;
  - tramo de vuelo dibujado;
  - helicópteros en la leyenda.
  - No hay sprite de helicóptero en `img/`: usar un ícono o agregar una imagen.
- [ ] **Tests:**
  - tope de 4;
  - cada comprobación rechazada sin cambios;
  - duración por distancia;
  - desembarco con capacidad y reservas;
  - orden de excedentes y empate por id;
  - regreso a la base;
  - un solo uso por operación;
  - dos vuelos simultáneos sin sobreocupar;
  - en vuelo no atacan;
  - partida completa.

---

## Punto 10: presupuesto y recursos

- [x] Presupuesto inicial desde el JSON (`initial_budget`).
- [x] Compra de soldados e ingenieros con costo; un rechazo no cambia nada.
- [x] El traslado terrestre no cuesta.
- [x] Cada máquina destruida suma su recompensa una sola vez.
- [x] Ningún saldo queda negativo.
- [~] **Disponible frente a reservado:** el modelo y la interfaz ya los distinguen, pero lo reservado **solo se usará con los vuelos** (punto 9). Hoy siempre vale 0.
- [~] **"Las torres no podrán construirse ni reubicarse una vez iniciado el enfrentamiento".** Hoy todas las torres del plan se construyen solas al crear la partida y no tienen costo. Confirmar si el profesor espera un paso previo en el que el jugador acepte o ajuste la distribución propuesta (y si construir torres debería costar).

---

## Punto 11: tiempo y consistencia

- [x] Reloj lógico en segundos, independiente del dibujo.
- [x] Agenda de eventos sobre el `MinHeap` propio, con el orden de coincidencias del PDF (ataques → salida → límite).
- [x] Coordina desplazamientos, ataques, decisiones del convoy y reconstrucciones.
- [ ] Coordinar **vuelos** (punto 9).
- [x] Una unidad no ocupa dos posiciones a la vez.
- [x] Los soldados en tránsito no atacan.
- [x] Ocupaciones más reservas ≤ 3.
- [x] Un puente destruido no permite iniciar nuevos cruces.
- [x] Una máquina eliminada no recibe ataques ni da más recompensa.
- [x] Los cambios de conectividad afectan las búsquedas posteriores.
- [x] Las tres condiciones de fin funcionan y las actualizaciones se detienen al terminar.

---

## Punto 12: persistencia y configuración del escenario

- [x] El usuario elige el JSON desde la interfaz, sin rutas fijas.
- [x] El JSON trae ambos grafos, candidatos, base, entrada y salida, convoy y parámetros.
- [~] **"El archivo contendrá … unidades".** Hoy el catálogo de soldados (costo, daño, alcance y frecuencia) está fijo en `core/tropa/soldier_catalog.py` con la tabla del PDF. Decidir si el JSON debe poder traer el catálogo o soldados iniciales, y documentarlo.
- [ ] **Documentar el esquema completo** ("cada equipo definirá y documentará su esquema"). El apartado "Formato inicial de escenario" del README no explica:
  - los campos de cada arista GE (`foot_time`, `moto_time`, `max_resistance`, `current_resistance`, `enabled`) ni los de GM (`length`, `speed`);
  - los parámetros nuevos (`combat_interval`, `bridge_rebuild_time`, `bridge_rebuild_people`, `engineer_cost`) ni sus valores por defecto.

  Una opción: generar y entregar un JSON Schema desde los modelos Pydantic.
- [ ] Agregar los parámetros de helicópteros cuando se haga el punto 9.
- [~] El escenario y la partida viven en memoria y se pierden si se reinicia el backend. El PDF no pide guardar partidas, pero conviene decirlo en el manual.

---

## Punto 13: presentación gráfica

- [ ] **⚠ El PDF dice "Utilicen Pygame para representar en dos dimensiones…".** El equipo decidió usar React + SVG en el navegador. Hay que **confirmarlo con el profesor** y **justificarlo en el manual técnico**: separación lógica/interfaz y verificación de algoritmos sin interfaz con `unittest`, como pide el punto 2. Es el mayor riesgo de evaluación.
- [x] Dibujar ambos grafos, la base, los candidatos, las torres, los soldados (en torres y en tránsito), el convoy y los puentes.
- [x] Cargar y validar escenarios, mostrando el error si el JSON es inválido.
- [x] Inspeccionar el árbol mínimo y la distribución propuesta, con el paso a paso de la selección.
- [~] Comprar soldados y ordenar transportes: **falta el transporte aéreo**.
- [~] **Consultar rutas y resultados algorítmicos.** Ya están BFS/DFS, la ruta más rápida de GM, el MST, el plan de torres y la ruta de cada decisión del convoy en la bitácora. Falta:
  - [ ] un **consultor de rutas en GE** (origen, destino, a pie o en moto, con su costo) sin tener que ordenar un traslado;
  - [ ] ver los **pesos de peligro w(e) y P(e)** de los corredores que usa el convoy (hoy solo se ve la ruta elegida y su costo total).
- [x] Observar la destrucción y la habilitación de los puentes (plano, tarjeta Puentes y bitácora).
- [~] **Consultar indicadores y resultado final.** El banner muestra el resultado. Falta un **resumen de indicadores al terminar**: tiempo, máquinas destruidas por tipo, recompensas, dinero gastado, ataques por torre o soldado, traslados y puentes caídos o reparados.
- [x] La interfaz explica qué operación ocurrió y por qué (bitácora con razones).
- [ ] **Mensajes de error en inglés en una interfaz en español.** Los rechazos de traslado y de presupuesto llegan con el texto del backend ("tower T1 has 0 free places…"). Traducirlos o mapearlos a mensajes en español en el front.
- [ ] Sprites: no hay imagen de **ingeniero** (se usa un ícono) ni de **helicóptero** (necesaria para el punto 9).

---

## Punto 14: entregables y sustentación

- [ ] **Manual de usuario:** no existe. Debe cubrir:
  - instalar y ejecutar;
  - cargar un escenario;
  - cada pestaña;
  - comprar unidades y ordenar traslados y vuelos;
  - leer la bitácora, las tarjetas y el resultado.
- [ ] **Manual técnico final.** `borrador-manual-tec.md` es un **borrador y está en `.gitignore`**: hay que pasarlo a un documento entregable. Le falta:
  - [ ] **modelo de dominio** (diagrama de clases o entidades y relaciones);
  - [x] grafos y representación (listas de adyacencia);
  - [~] responsabilidades por capa y carpeta (está, pero hay que actualizarlo y unificarlo);
  - [ ] **esquema JSON** completo (ver punto 12);
  - [x] invariantes y validación;
  - [x] decisiones del equipo (están repartidas; juntarlas en una tabla);
  - [~] **análisis de complejidad** (está por sección; falta una tabla resumen y el punto 9);
  - [ ] **reporte de uso de inteligencia artificial** (obligatorio, no existe).
- [~] **Dos escenarios JSON de distinta complejidad y datos.** Existen `ejemplo-minimo.json` y `ejemplo-completo.json`, pero el mínimo **no tiene puentes, helipuertos ni posiciones de tránsito**, y tiene un solo candidato. Rehacerlo como un segundo escenario real, más chico, que use puentes, desgaste, reparaciones y vuelos. Documentar los dos y marcar la casilla del README.
- [~] **Comentarios en inglés.** Docstrings y JSDoc están en inglés. Revisar los restos en español, por ejemplo los mensajes de `estructurasAux/queue/queue.py` ("no se puede retirar…") y de otras estructuras auxiliares.
- [~] **Instrucciones de instalación y ejecución:** están en el README. Probar desde un clon limpio (venv, `requirements.txt`, `npm install`, puertos).
- [ ] **Aportes verificables en Git.**
  - Hay **mucho trabajo sin commitear** en la rama `joaquin`: puntos 7 y 8, presupuesto, sprites, tarjetas de simulación, `ScenarioLoadButton` y otros. Hacer commits por partes y abrir un PR a `main`.
  - Que ambos integrantes tengan aportes visibles.
- [ ] **Video de la solución en una segunda lengua**, con estructuras y algoritmos y con la participación de todos.
- [ ] **Videotutorial** del sistema funcionando.
- [ ] **Preparar la sustentación:** cada integrante debe poder explicar las estructuras (heap, cola sobre lista enlazada, pila, listas de adyacencia), Dijkstra, Prim, la selección de torres, la navegación, el reloj y el efecto de cada operación sobre los grafos, y aguantar cambios de código en vivo.

---

## Punto 2: alcance y decisiones (justificaciones pendientes)

- [x] Dos grafos con estructuras propias (listas de adyacencia) y sin NetworkX.
- [x] Lógica, algoritmos e interfaz separados; algoritmos verificados sin interfaz (161 tests con `unittest`).
- [x] Entidades definidas: posiciones, conexiones, torres, soldados, unidades enemigas, transportes y eventos.
- [~] **Justificar las estructuras auxiliares** de rutas (cola), prioridades (heap), eventos (heap) y **ocupación de torres**. Esta última usa listas de Python en `Tower` (`_occupants`, `_reservations`): justificar el tamaño acotado a 3 en el manual, o usar una estructura propia.
- [ ] **Demostrar** cómo se almacenan y actualizan vértices, aristas y propiedades: un ejemplo paso a paso en el manual.

---

## Calidad y deuda técnica (no lo pide el PDF, pero conviene)

- [ ] **README desactualizado:**
  - "Completado" dice "Creación y consulta de vértices" y "aristas **dirigidas** con peso", pero los grafos son no dirigidos y ya no hay endpoints de creación;
  - menciona **D3.js** como tecnología;
  - la plantilla "Registro de cambios" nunca se llenó.
- [ ] **Dependencia sin uso:** `d3` y `@types/d3` están en `frontend/package.json` y ningún archivo de `src/` los importa. Quitarlos o usarlos.
- [ ] **`Simulation` acumula muchas responsabilidades** (soldados, ingenieros, traslados, cola de reparación, trabajos, contadores). Evaluar separarla en registros (por ejemplo `UnitRoster` o `RepairBoard`) para respetar mejor el principio de responsabilidad única del `CLAUDE.md`.
- [ ] **No hay tests de frontend** (los adaptadores de `presentation/` son funciones puras y se podrían probar con Vitest).
- [~] **`CLAUDE.md` está en `.gitignore`:** las reglas de arquitectura del equipo no se comparten por Git. Decidir si se versiona.
- [~] Las carpetas `img/` y `pixel_art_sprites_svg/` están ignoradas; las copias que usa el front están versionadas en `frontend/src/assets/units/`.
- [ ] **Casos borde por probar** cuando exista el punto 9:
  - vuelos y traslados que reservan la misma torre a la vez;
  - un vuelo que llega en el mismo instante que un tick;
  - un helicóptero sin usos;
  - excedentes cuando todas las torres están llenas.

---

## Orden sugerido

1. **Commitear lo que ya funciona** (puntos 7 y 8, presupuesto, interfaz), para no perderlo y para que cuente en Git.
2. **Punto 9** completo, porque es lo único del enunciado sin empezar, junto con el cobro reservado del punto 10.
3. **Confirmar con el profesor lo de Pygame** y, según la respuesta, justificarlo en el manual.
4. Rehacer `ejemplo-minimo.json` y **documentar el esquema JSON**.
5. **Indicadores finales**, **consultor de rutas en GE** y **mensajes de error en español**.
6. **Manual técnico** (con modelo de dominio y reporte de IA) y **manual de usuario**.
7. Limpiar el README y la dependencia de `d3`.
8. Videos y ensayo de la sustentación.
