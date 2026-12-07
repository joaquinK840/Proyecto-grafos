if __package__.startswith("backend."):
    from ...vuelo.flight import Flight
    from ...vuelo.flight_stop import FlightStop, FlightStopKind
    from ...vuelo.funciones.validate_flight_request import validate_flight_request
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .schedule_flight_arrival import schedule_flight_arrival
else:
    from core.vuelo.flight import Flight
    from core.vuelo.flight_stop import FlightStop, FlightStopKind
    from core.vuelo.funciones.validate_flight_request import validate_flight_request
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.schedule_flight_arrival import schedule_flight_arrival


def order_flight(simulation, helicopter_id: str, origin_id: str, destination_id: str,
                 soldier_ids: list):
    """Authorize a complete helicopter operation (point 9).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        helicopter_id: aircraft to use.
        origin_id: pickup position.
        destination_id: tower chosen for the soldiers.
        soldier_ids: soldiers to carry (1 to 4).
    Returns:
        Flight: the authorized operation, already taking off.
    How it works:
        1. The confrontation must still be editable and
           ``validate_flight_request`` runs every check and plans where each
           passenger goes; if anything fails nothing changes.
        2. Every planned place is reserved now ("las reservas de capacidad
           impedirán sobreocupaciones por vuelos simultáneos"). A place in
           the pickup tower itself is a conditional reservation that only
           counts once this flight collects the group.
        3. The passengers are booked (no other order can take them), the
           fixed cost is reserved in the budget and the aircraft is
           dispatched (one use for the whole operation).
        4. The itinerary is pickup -> planned towers -> base, and the first
           leg starts now.
    Raises:
        SimulationStateError: if the confrontation already ended.
        FlightRejectedError: if a check fails.
    """
    simulation.require_editable()
    fleet = simulation.get_fleet()
    plan = validate_flight_request(
        simulation.get_elevated(), simulation.get_towers(), simulation.find_tower,
        simulation.get_soldiers().find, fleet.get_helicopters().find, simulation.get_budget(),
        helicopter_id, origin_id, destination_id, soldier_ids,
    )
    flight_id = simulation.get_ids().next("flight")
    leaving_origin = {soldier.get_id() for soldier in plan.soldiers
                      if soldier.get_tower_id() == origin_id}
    stops = [FlightStop(FlightStopKind.PICKUP, plan.origin, tuple(soldier_ids))]
    reserved_towers = {}
    for tower, assigned_ids in plan.tower_assignments:
        for soldier_id in assigned_ids:
            if tower.get_id() == origin_id and leaving_origin:
                tower.reserve_after_departure(soldier_id, flight_id, leaving_origin)
            else:
                tower.reserve(soldier_id)
            reserved_towers[soldier_id] = tower
        stops.append(FlightStop(FlightStopKind.TOWER, tower.get_vertex(), assigned_ids))
    stops.append(FlightStop(FlightStopKind.BASE, simulation.get_base(),
                            plan.unassigned_soldier_ids))

    for soldier in plan.soldiers:
        soldier.reserve_for_flight()
    simulation.get_budget().reserve(plan.helicopter.get_flight_cost())
    plan.helicopter.dispatch(flight_id)
    flight = Flight(flight_id, plan.helicopter, list(plan.soldiers), plan.origin,
                    plan.destination, stops, reserved_towers)
    fleet.get_flights().add(flight)
    schedule_flight_arrival(simulation, flight, simulation.get_time())

    simulation.get_log().record(LogEntry(simulation.get_time(), LogKind.FLIGHT_ORDERED, {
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
        "cost": plan.helicopter.get_flight_cost(),
        "route": flight.remaining_route_ids(),
        "arrival_time": flight.estimated_arrival(),
    }))
    return flight
