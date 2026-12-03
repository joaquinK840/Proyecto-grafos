if __package__.startswith("backend."):
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from ...vuelo.flight_stop import FlightStopKind
    from ...tropa.soldier_status import SoldierStatus
else:
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.vuelo.flight_stop import FlightStopKind
    from core.tropa.soldier_status import SoldierStatus


def handle_flight_arrival(simulation, event: ScheduledEvent) -> None:
    """Resolve one helicopter stop and schedule the next leg, if any."""
    flight = simulation.find_flight(event.subject_id)
    if flight is None:
        return

    stop = flight.finish_leg()
    if stop.kind is FlightStopKind.PICKUP:
        tower = simulation.find_tower(stop.vertex.get_id())
        for soldier in flight.get_passengers():
            soldier.release_flight_reservation()
            if tower is not None and soldier.get_status() is SoldierStatus.IN_TOWER:
                tower.leave(soldier.get_id())
            else:
                soldier.depart()
        if tower is not None:
            tower.activate_departure_reservations(flight.get_id())
        flight.board()
        simulation.record(LogEntry(event.time, LogKind.FLIGHT_PICKUP, {
            "flight_id": flight.get_id(),
            "origin": stop.vertex.get_id(),
            "soldier_ids": [soldier.get_id() for soldier in flight.get_onboard_soldiers()],
        }))
    elif stop.kind is FlightStopKind.TOWER:
        tower = simulation.find_tower(stop.vertex.get_id())
        for soldier in flight.unload(stop.soldier_ids):
            tower.arrive(soldier, event.time)
        simulation.record(LogEntry(event.time, LogKind.FLIGHT_DISTRIBUTION, {
            "flight_id": flight.get_id(),
            "tower_id": tower.get_id(),
            "soldier_ids": list(stop.soldier_ids),
        }))
    else:
        for soldier in flight.unload(stop.soldier_ids):
            soldier.stand_at(stop.vertex.get_id(), stop.vertex.is_base())
        flight.finish()
        helicopter = flight.get_helicopter()
        helicopter.finish_flight(simulation.get_elevated().get_base())
        simulation.get_budget().commit_reservation(helicopter.get_cost())
        simulation.drop_flight(flight.get_id())
        simulation.record(LogEntry(event.time, LogKind.FLIGHT_COMPLETED, {
            "flight_id": flight.get_id(),
            "helicopter_id": helicopter.get_id(),
            "returned_soldier_ids": list(stop.soldier_ids),
            "cost": helicopter.get_cost(),
            "uses_remaining": helicopter.get_uses_remaining(),
        }))
        return

    flight.next_leg(event.time)
    simulation.get_clock().schedule(ScheduledEvent(
        flight.get_arrival_time(), EventKind.FLIGHT_ARRIVAL, flight.get_id(),
    ))
