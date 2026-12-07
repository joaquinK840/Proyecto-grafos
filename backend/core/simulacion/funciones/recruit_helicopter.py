if __package__.startswith("backend."):
    from ...helicoptero.helicopter import Helicopter
    from ...helicoptero.helicopter_errors import HelicopterLimitError
    from ..log_kind import LogKind
    from .purchase_unit import purchase_unit
else:
    from core.helicoptero.helicopter import Helicopter
    from core.helicoptero.helicopter_errors import HelicopterLimitError
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.purchase_unit import purchase_unit


def recruit_helicopter(simulation):
    """Buy a helicopter; it appears at the base (point 9, team decision).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
    Returns:
        Helicopter: the new aircraft, with every use available.
    How it works:
        The confrontation starts without aircraft and can buy up to
        ``helicopter_count``. The limit is checked first; then
        ``purchase_unit`` pays ``helicopter_purchase_cost`` and creates it.
    Raises:
        SimulationStateError: if the confrontation already ended.
        HelicopterLimitError: if the fleet is complete.
        InsufficientBudgetError: if the available money is not enough.
    """
    simulation.require_editable()
    fleet = simulation.get_fleet()
    settings = fleet.get_settings()
    if fleet.is_full():
        raise HelicopterLimitError(f"helicopter limit reached: {settings.max_count} configured")
    return purchase_unit(
        simulation, settings.purchase_cost,
        lambda base: Helicopter(simulation.get_ids().next("helicopter"), base, settings),
        fleet.get_helicopters().add, LogKind.HELICOPTER_RECRUITED,
        lambda helicopter: {"helicopter_id": helicopter.get_id()},
    )
