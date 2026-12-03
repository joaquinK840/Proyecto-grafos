if __package__.startswith("backend."):
    from ...helicoptero.helicopter import Helicopter
    from ...helicoptero.helicopter_errors import HelicopterLimitError
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..simulation_status import SimulationStatus
else:
    from core.helicoptero.helicopter import Helicopter
    from core.helicoptero.helicopter_errors import HelicopterLimitError
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.simulation_status import SimulationStatus


def recruit_helicopter(simulation):
    """Buy a helicopter from the configured fleet at the base."""
    simulation.require_status(SimulationStatus.SETUP, SimulationStatus.RUNNING)
    settings = simulation.get_helicopter_settings()
    if len(simulation.get_helicopters()) >= settings.max_count:
        raise HelicopterLimitError(
            f"helicopter limit reached: {settings.max_count} configured"
        )

    budget = simulation.get_budget()
    budget.spend(settings.purchase_cost)
    helicopter = Helicopter(
        simulation.next_helicopter_id(),
        simulation.get_elevated().get_base(),
        settings.speed,
        settings.flight_cost,
        settings.max_uses,
    )
    simulation.register_helicopter(helicopter)
    simulation.record(LogEntry(simulation.get_time(), LogKind.HELICOPTER_RECRUITED, {
        "helicopter_id": helicopter.get_id(),
        "base_id": simulation.get_elevated().get_base().get_id(),
        "cost": settings.purchase_cost,
        "available": budget.get_available(),
    }))
    return helicopter
