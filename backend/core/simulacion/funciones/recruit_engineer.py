if __package__.startswith("backend."):
    from ...ingeniero.engineer import Engineer
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..simulation_status import SimulationStatus
    from .dispatch_repairs import dispatch_repairs
else:
    from core.ingeniero.engineer import Engineer
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.dispatch_repairs import dispatch_repairs


def recruit_engineer(simulation):
    """Buy an engineer with the budget; it appears at the base.

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
    Returns:
        Engineer: the new engineer, AT_BASE.
    How it works:
        1. Pays ``engineer_cost`` from the available budget
           (``Budget.spend`` fails without changes when it is not enough,
           and then no engineer id is used).
        2. Creates the engineer at the base and records the purchase.
        3. Tries to dispatch the repair queue: if a bridge was waiting for
           this engineer, the crew leaves immediately.
    Raises:
        SimulationStateError: if the confrontation already ended.
        InsufficientBudgetError: if the available money is not enough.
    """
    simulation.require_status(SimulationStatus.SETUP, SimulationStatus.RUNNING)
    cost = simulation.get_repair_settings().engineer_cost
    budget = simulation.get_budget()
    budget.spend(cost)

    base_id = simulation.get_elevated().get_base().get_id()
    engineer = Engineer(simulation.next_engineer_id(), base_id)
    simulation.register_engineer(engineer)
    simulation.record(LogEntry(simulation.get_time(), LogKind.ENGINEER_RECRUITED, {
        "engineer_id": engineer.get_id(),
        "cost": cost,
        "base_id": base_id,
        "available": budget.get_available(),
    }))
    dispatch_repairs(simulation, simulation.get_time())
    return engineer
