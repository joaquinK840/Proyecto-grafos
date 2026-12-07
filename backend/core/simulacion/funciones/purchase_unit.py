if __package__.startswith("backend."):
    from ..log_entry import LogEntry
else:
    from core.simulacion.log_entry import LogEntry


def purchase_unit(simulation, cost: int, create, add, log_kind, describe):
    """Buy any unit or building of the resistance (point 10).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        cost: price of the unit.
        create: function base -> new unit (units take their id from the
            confrontation ``IdSequence`` and appear at the base; a tower
            ignores the base and stands on its own position).
        add: function unit -> None that stores it (``Registry.add`` or
            ``Simulation.add_tower``).
        log_kind: LogKind of the purchase entry.
        describe: function unit -> dict with its own log data.
    Returns:
        The new unit.
    How it works:
        The single purchase flow shared by soldiers, engineers,
        helicopters and towers:
          1. the confrontation must still be editable;
          2. ``Budget.spend`` pays the cost or fails without changes, so a
             rejected purchase does not even use an id;
          3. the unit is created, stored and the purchase is recorded with
             the money left.
    Raises:
        SimulationStateError: if the confrontation already ended.
        InsufficientBudgetError: if the available money is not enough.
    """
    simulation.require_editable()
    budget = simulation.get_budget()
    budget.spend(cost)
    base = simulation.get_base()
    unit = create(base)
    add(unit)
    simulation.get_log().record(LogEntry(simulation.get_time(), log_kind, {
        **describe(unit),
        "cost": cost,
        "base_id": base.get_id(),
        "available": budget.get_available(),
    }))
    return unit
