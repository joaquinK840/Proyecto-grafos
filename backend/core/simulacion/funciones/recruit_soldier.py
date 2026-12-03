if __package__.startswith("backend."):
    from ...tropa.soldier import Soldier
    from ...tropa.soldier_catalog import get_soldier_stats
    from ...tropa.soldier_type import SoldierType
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..simulation_status import SimulationStatus
else:
    from core.tropa.soldier import Soldier
    from core.tropa.soldier_catalog import get_soldier_stats
    from core.tropa.soldier_type import SoldierType
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.simulation_status import SimulationStatus


def recruit_soldier(simulation, soldier_type: SoldierType):
    """Buy a soldier with the budget; it appears at the base (points 7 and 10).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        soldier_type: specialty to buy.
    Returns:
        Soldier: the new soldier, AT_BASE.
    How it works:
        1. Checks the state and the type.
        2. Pays the cost of the specialty (``SOLDIER_CATALOG``) from the
           available budget; ``Budget.spend`` fails without changes if the
           balance would become negative, and then no soldier id is used.
        3. Creates the soldier at the base, registers it and records the
           purchase with the money left.
    Raises:
        SimulationStateError: if the confrontation already ended.
        TypeError: if the type is not a SoldierType.
        InsufficientBudgetError: if the available money is not enough.
    """
    simulation.require_status(SimulationStatus.SETUP, SimulationStatus.RUNNING)
    if not isinstance(soldier_type, SoldierType):
        raise TypeError("soldier_type must be a SoldierType")
    cost = get_soldier_stats(soldier_type).cost
    budget = simulation.get_budget()
    budget.spend(cost)

    base = simulation.get_elevated().get_base()
    soldier = Soldier(simulation.next_soldier_id(soldier_type), soldier_type, base.get_id())
    simulation.register_soldier(soldier)
    simulation.record(LogEntry(simulation.get_time(), LogKind.SOLDIER_RECRUITED, {
        "soldier_id": soldier.get_id(),
        "soldier_type": soldier_type.value,
        "cost": cost,
        "base_id": base.get_id(),
        "available": budget.get_available(),
    }))
    return soldier
