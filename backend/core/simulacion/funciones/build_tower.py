if __package__.startswith("backend."):
    from ...torre.funciones.validate_tower_site import validate_tower_site
    from ...torre.tower import Tower
    from ..log_kind import LogKind
    from .purchase_unit import purchase_unit
else:
    from core.torre.funciones.validate_tower_site import validate_tower_site
    from core.torre.tower import Tower
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.purchase_unit import purchase_unit


def build_tower(simulation, vertex_id: str) -> Tower:
    """Build a tower where the player chose (setup or during the game).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        vertex_id: GE tower candidate chosen by the player.
    Returns:
        Tower: the new, empty tower.
    How it works:
        1. The confrontation must be editable and ``validate_tower_site``
           checks the position (candidate, free, limit K) before anything
           changes.
        2. ``purchase_unit`` pays ``tower_cost``, adds the tower and records
           TOWER_BUILT. From then on combat, danger, transports and flights
           see it, because they always read ``get_towers()``.
    Raises:
        SimulationStateError: if the confrontation already ended.
        VertexNotFoundError: if the position does not exist.
        TowerPlacementError: if the position cannot hold a tower.
        InsufficientBudgetError: if the money is not enough (nothing changes).
    """
    simulation.require_editable()
    settings = simulation.get_tower_settings()
    vertex = validate_tower_site(simulation.get_elevated(), simulation.get_towers(), settings,
                                 vertex_id)
    return purchase_unit(
        simulation, settings.cost, lambda base: Tower(vertex), simulation.add_tower,
        LogKind.TOWER_BUILT, lambda tower: {"tower_id": tower.get_id()},
    )