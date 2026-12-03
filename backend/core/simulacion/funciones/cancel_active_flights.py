if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind


def cancel_active_flights(simulation, time: float) -> None:
    """Cancel remaining flight legs when the confrontation ends."""
    base = simulation.get_elevated().get_base()
    for flight in simulation.get_flights():
        onboard = flight.cancel()
        for soldier in flight.get_passengers():
            soldier.release_flight_reservation()
        for soldier in onboard:
            soldier.stand_at(base.get_id(), True)
        for soldier_id, tower in flight.get_reserved_towers().items():
            tower.cancel_reservation(soldier_id)
        helicopter = flight.get_helicopter()
        helicopter.finish_flight(base)
        simulation.get_budget().commit_reservation(helicopter.get_cost())
        simulation.drop_flight(flight.get_id())
        simulation.record(LogEntry(time, LogKind.FLIGHT_CANCELLED, {
            "flight_id": flight.get_id(),
            "helicopter_id": helicopter.get_id(),
            "reason": "simulation_finished",
            "returned_soldier_ids": [soldier.get_id() for soldier in onboard],
            "cost": helicopter.get_cost(),
            "uses_remaining": helicopter.get_uses_remaining(),
        }))
