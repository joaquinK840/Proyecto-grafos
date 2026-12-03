if __package__.startswith("backend."):
    from ...traslado.funciones.validate_transport_request import validate_transport_request
    from ...traslado.trip import Trip
    from ...tropa.soldier_status import SoldierStatus
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..simulation_status import SimulationStatus
    from .schedule_trip_arrival import schedule_trip_arrival
else:
    from core.traslado.funciones.validate_transport_request import validate_transport_request
    from core.traslado.trip import Trip
    from core.tropa.soldier_status import SoldierStatus
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.schedule_trip_arrival import schedule_trip_arrival


def order_transport(simulation, origin_id: str, destination_id: str, mode, soldier_ids: list):
    """Accept and start a ground transport of soldiers (point 7).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        origin_id: GE position where the soldiers are.
        destination_id: GE position where they go.
        mode: TravelMode (FOOT: 1 soldier, MOTO: 1 or 2).
        soldier_ids: soldiers to move.
    Returns:
        Trip: the accepted transport, already on its first edge.
    How it works:
        1. ``validate_transport_request`` runs every check first (origin,
           destination, soldiers available at the origin, route for the
           mode, capacity of the destination tower counting reservations);
           if one fails nothing has been modified.
        2. Confirms one reservation per soldier in the destination tower,
           so simultaneous transports can never overfill it.
        3. The soldiers leave: from a tower through ``Tower.leave`` (they
           stop attacking and free their place), otherwise ``depart``. From
           now on they are in transit and do not attack.
        4. Creates the Trip, enters the first edge at the current time and
           schedules its arrival; records the order with its route and the
           estimated arrival.
        Ground transport is free (point 10), so the budget is not touched.
        In SETUP the clock is at 0, so the soldiers leave when it starts.
    Raises:
        SimulationStateError: if the confrontation already ended.
        TransportRejectedError: if a check fails.
    """
    simulation.require_status(SimulationStatus.SETUP, SimulationStatus.RUNNING)
    request = validate_transport_request(
        simulation.get_elevated(), simulation.get_towers(), simulation.get_soldier_registry(),
        origin_id, destination_id, mode, list(soldier_ids),
    )
    now = simulation.get_time()

    if request.tower is not None:
        for soldier in request.soldiers:
            request.tower.reserve(soldier.get_id())
    left_towers = []
    for soldier in request.soldiers:
        if soldier.get_status() is SoldierStatus.IN_TOWER:
            left_towers.append(soldier.get_tower_id())
            simulation.find_tower(soldier.get_tower_id()).leave(soldier.get_id())
        else:
            soldier.depart()

    trip = Trip(simulation.next_trip_id(), request.mode, request.soldiers,
                request.origin, request.destination, request.route)
    trip.start_leg(now)
    simulation.register_trip(trip)
    schedule_trip_arrival(simulation, trip)
    simulation.record(LogEntry(now, LogKind.TRANSPORT_ORDERED, {
        "trip_id": trip.get_id(),
        "mode": request.mode.value,
        "soldier_ids": [soldier.get_id() for soldier in request.soldiers],
        "origin": request.origin.get_id(),
        "destination": request.destination.get_id(),
        "route": [vertex.get_id() for vertex in request.route.vertices],
        "travel_time": request.route.cost,
        "arrival_time": trip.get_estimated_arrival(),
        "tower_reserved": request.tower is not None,
        "left_towers": left_towers,
    }))
    return trip
