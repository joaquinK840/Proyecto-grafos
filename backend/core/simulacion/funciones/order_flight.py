if __package__.startswith("backend."):
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from ...vuelo.flight import Flight
    from ...vuelo.flight_stop import FlightStop, FlightStopKind
    from ...vuelo.funciones.validate_flight_request import validate_flight_request
else:
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.vuelo.flight import Flight
    from core.vuelo.flight_stop import FlightStop, FlightStopKind
    from core.vuelo.funciones.validate_flight_request import validate_flight_request


def order_flight(simulation, helicopter_id: str, origin_id: str,
                 destination_id: str, soldier_ids: list):
    """Reserve resources and schedule one complete helicopter operation."""
    plan = validate_flight_request(
        simulation, helicopter_id, origin_id, destination_id, soldier_ids,
    )
    flight_id = simulation.next_flight_id()
    base = simulation.get_elevated().get_base()
    stops = [FlightStop(FlightStopKind.PICKUP, plan.origin, tuple(soldier_ids))]
    reserved_towers = {}
    departing_from_origin = {
        soldier.get_id() for soldier in plan.soldiers
        if soldier.get_tower_id() == origin_id
    }

    for tower, assigned_ids in plan.tower_assignments:
        for soldier_id in assigned_ids:
            if tower.get_id() == origin_id and departing_from_origin:
                tower.reserve_after_departure(
                    soldier_id, flight_id, departing_from_origin,
                )
            else:
                tower.reserve(soldier_id)
            reserved_towers[soldier_id] = tower
        stops.append(FlightStop(FlightStopKind.TOWER, tower.get_vertex(), assigned_ids))

    for soldier in plan.soldiers:
        soldier.reserve_for_flight()
    simulation.get_budget().reserve(plan.helicopter.get_cost())
    plan.helicopter.dispatch(flight_id)
    stops.append(FlightStop(
        FlightStopKind.BASE, base, plan.unassigned_soldier_ids,
    ))
    flight = Flight(
        flight_id, plan.helicopter, list(plan.soldiers), plan.origin,
        plan.destination, stops, reserved_towers,
    )
    simulation.register_flight(flight)

    flight.next_leg(simulation.get_time())
    simulation.get_clock().schedule(ScheduledEvent(
        flight.get_arrival_time(), EventKind.FLIGHT_ARRIVAL, flight_id,
    ))
    simulation.record(LogEntry(simulation.get_time(), LogKind.FLIGHT_ORDERED, {
        "flight_id": flight_id,
        "helicopter_id": helicopter_id,
        "origin": origin_id,
        "destination": destination_id,
        "soldier_ids": list(soldier_ids),
        "tower_assignments": [
            {"tower_id": tower.get_id(), "soldier_ids": list(assigned_ids)}
            for tower, assigned_ids in plan.tower_assignments
        ],
        "returning_soldier_ids": list(plan.unassigned_soldier_ids),
        "cost": plan.helicopter.get_cost(),
        "route": flight.remaining_route_ids(),
        "arrival_time": flight.estimated_arrival(),
    }))
    return flight
