if __package__.startswith("backend."):
    from ...ingeniero.engineer import Engineer
    from ..log_kind import LogKind
    from .dispatch_repairs import dispatch_repairs
    from .purchase_unit import purchase_unit
else:
    from core.ingeniero.engineer import Engineer
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.dispatch_repairs import dispatch_repairs
    from core.simulacion.funciones.purchase_unit import purchase_unit


def recruit_engineer(simulation):
    """Buy an engineer; it appears at the base (point 8, team decision).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
    Returns:
        Engineer: the new engineer, AT_BASE.
    How it works:
        Pays ``engineer_cost`` through ``purchase_unit`` and then tries to
        dispatch the repair queue: if a bridge was waiting for this
        engineer, the crew leaves immediately.
    Raises:
        SimulationStateError / InsufficientBudgetError: see ``purchase_unit``.
    """
    repairs = simulation.get_repairs()
    engineer = purchase_unit(
        simulation, repairs.get_settings().engineer_cost,
        lambda base: Engineer(simulation.get_ids().next("engineer"), base.get_id()),
        repairs.get_engineers().add, LogKind.ENGINEER_RECRUITED,
        lambda unit: {"engineer_id": unit.get_id()},
    )
    dispatch_repairs(simulation, simulation.get_time())
    return engineer
