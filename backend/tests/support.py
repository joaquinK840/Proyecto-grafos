"""Helpers shared by the tests (one copy of each, used by every test module).

- Scenario files: ``read_scenario`` and ``simulation_service``.
- Small queries: ``ids``, ``kinds_of`` and ``find_edge``.
- Pure combat/clock tests: ``make_elevated``, ``install`` and
  ``default_rules`` build simulations without going through transports
  (the application has no way to place a soldier directly in a tower).
"""
import json
import pathlib

from backend.core.arista.GE.connection_type import ConnectionType
from backend.core.arista.GE.edgeGE import EdgeGE
from backend.core.grafo.GE.graphGE import GraphGE
from backend.core.helicoptero.helicopter_settings import HelicopterSettings
from backend.core.oleada.wave_rules import WaveRules
from backend.core.reparacion.repair_settings import RepairSettings
from backend.core.torre.tower_settings import TowerSettings
from backend.core.tropa.soldier_purchase_costs import SoldierPurchaseCosts
from backend.core.vertice.GE.position_type import PositionType
from backend.core.vertice.GE.vertexGE import VertexGE
from backend.repository.scenario_repository import ScenarioRepository
from backend.repository.simulation_repository import SimulationRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.service.scenario.scenario import ScenarioService
from backend.service.simulation.simulation import SimulationService

SCENARIOS_DIR = pathlib.Path(__file__).resolve().parents[2] / "scenarios"


def make_elevated(towers=()) -> GraphGE:
    """Build a GE with a base B joined by a path to every tower position.

    Receives:
        towers: Tower list whose positions are added to the graph.
    Returns:
        GraphGE: base B (1, 1) plus the tower positions; each edge takes
        1 s on foot and by motorcycle.
    """
    graph = GraphGE()
    base = VertexGE("B", 1, 1, PositionType.BASE)
    graph.add_vertex(base)
    for tower in towers:
        vertex = tower.get_vertex()
        graph.add_vertex(vertex)
        graph.add_edge(EdgeGE(f"B-{vertex.get_id()}", base, vertex, ConnectionType.PATH,
                              foot_time=1, moto_time=1))
    return graph


def install(simulation, tower_id: str, soldier_type):
    """Buy a soldier and make it arrive at a tower at the current time.

    Receives:
        simulation: Simulation (pays the soldier from its budget).
        tower_id: built tower.
        soldier_type: specialty.
    Returns:
        Soldier: the stationed soldier.
    """
    soldier = simulation.recruit_soldier(soldier_type)
    simulation.find_tower(tower_id).arrive(soldier, simulation.get_time())
    return soldier


def default_rules() -> dict:
    """Return the scenario rules a test simulation needs (the JSON defaults).

    Receives: nothing.
    Returns:
        dict: ``repairs``, ``helicopter_settings``, ``soldier_costs``,
        ``tower_settings``, ``wave_rules`` and ``suggested_tower_ids``
        keyword arguments for ``Simulation``, with the same values as the
        defaults of ``parameters_schema`` (no suggestions).
    """
    return {
        "repairs": RepairSettings(rebuild_time=10.0, crew_size=2, engineer_cost=100),
        "helicopter_settings": HelicopterSettings(max_count=1, speed=10.0, purchase_cost=100,
                                                  flight_cost=100, max_uses=3),
        "soldier_costs": SoldierPurchaseCosts(infantry=100, sniper=300, artillery=500),
        "tower_settings": TowerSettings(cost=200, limit=8),
        "wave_rules": WaveRules(initial_robots=5, robots_per_wave=5, truck_every=2,
                                trucks_per_step=2, tank_every=3, tanks_per_step=2),
        "suggested_tower_ids": [],
    }


def read_scenario(name: str = "ejemplo-completo.json") -> dict:
    """Read a scenario file of the ``scenarios/`` folder.

    Receives:
        name: file name inside ``scenarios/``.
    Returns:
        dict: the parsed JSON, a fresh copy a test may modify.
    """
    return json.loads((SCENARIOS_DIR / name).read_text(encoding="utf-8"))


def simulation_service(data: dict, scenarios: ScenarioRepository = None) -> SimulationService:
    """Load a scenario and return a simulation service over it.

    Receives:
        data: scenario JSON (for example from ``read_scenario``).
        scenarios: repository to load into (a new one by default).
    Returns:
        SimulationService: service with the scenario loaded and a new
        simulation repository (call ``create()`` to start a game).
    """
    scenarios = scenarios or ScenarioRepository()
    ScenarioService(scenarios).load(ScenarioPayload.model_validate(data))
    return SimulationService(scenarios, SimulationRepository())


def ids(items) -> list:
    """Return the identifiers of vertices, edges or units (receives any ``get_id`` objects)."""
    return [item.get_id() for item in items]


def kinds_of(entries) -> list:
    """Return the kinds of some log entries (receives LogEntry list, returns LogKind list)."""
    return [entry.kind for entry in entries]


def find_edge(graph, edge_id: str):
    """Return an edge of a graph by id (receives the graph and the id, returns the edge)."""
    return next(edge for edge in graph.get_edges() if edge.get_id() == edge_id)


def robots_only(robots: int = 1) -> WaveRules:
    """Return wave rules where every wave is just some robots.

    Receives:
        robots: robots of every wave (> 0).
    Returns:
        WaveRules: no growth, no trucks and no tanks (small, predictable
        waves for clock and combat tests).
    """
    return WaveRules(initial_robots=robots, robots_per_wave=0, truck_every=1,
                     trucks_per_step=0, tank_every=1, tanks_per_step=0)


def fund_towers(data: dict, count: int = None) -> dict:
    """Add the price of some towers to the initial budget of a scenario JSON.

    Receives:
        data: scenario JSON (modified in place).
        count: towers the test will build (``tower_limit`` by default).
    Returns:
        dict: the same JSON, so building them leaves the original budget free.
    """
    parameters = data.setdefault("parameters", {})
    if count is None:
        count = parameters.get("tower_limit", 0)
    parameters["initial_budget"] = parameters.get("initial_budget", 0) + \
        parameters.get("tower_cost", 200) * count
    return data


def build_towers(simulation, tower_ids=None):
    """Build towers on a confrontation (paid from its budget).

    Receives:
        simulation: Simulation in SETUP or RUNNING.
        tower_ids: GE candidates in building order (the suggested plan,
            point 4, by default; in ejemplo-completo T1, T3, T2, T4).
    Returns:
        Simulation: the same confrontation, for chaining.
    """
    if tower_ids is None:
        tower_ids = simulation.get_suggested_tower_ids()
    for tower_id in tower_ids:
        simulation.build_tower(tower_id)
    return simulation


def create_with_towers(service: SimulationService):
    """Create a confrontation and build the suggested towers on it.

    Receives:
        service: SimulationService over a scenario funded with ``fund_towers``.
    Returns:
        Simulation: in SETUP, with the towers of the plan built and paid.
    """
    return build_towers(service.create())