if __package__.startswith("backend."):
    from ...traslado.funciones.validate_transport_request import validate_transport_request
    from ...traslado.trip import Trip
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .depart_soldier import depart_soldier
    from .launch_trip import launch_trip
else:
    from core.traslado.funciones.validate_transport_request import validate_transport_request
    from core.traslado.trip import Trip
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.depart_soldier import depart_soldier
    from core.simulacion.funciones.launch_trip import launch_trip


def order_transport(simulation, origin_id: str, destination_id: str, mode, soldier_ids: list):
    """Accept and start a ground transport of soldiers (point 7).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        origin_id: GE position where the soldiers are.
        destination_id: built tower where they go.
        mode: TravelMode (FOOT: 1 soldier, MOTO: 1 or 2).
        soldier_ids: soldiers to move.
    Returns:
        Trip: the accepted transport, already on its first edge.
    How it works:
        1. ``validate_transport_request`` runs every check first; if one
           fails nothing has been modified.
        2. Confirms one reservation per soldier in the destination tower, so
           simultaneous transports can never overfill it.
        3. The soldiers leave (``depart_soldier``): from a tower they stop
           attacking and free their place at once.
        4. ``launch_trip`` starts the trip; the order is recorded with its
           route and estimated arrival.
        Ground transport is free (point 10). In SETUP the clock is at 0, so
        the soldiers leave when it starts.
    Raises:
        SimulationStateError: if the confrontation already ended.
        TransportRejectedError: if a check fails.
    """
    simulation.require_editable()
    request = validate_transport_request(
        simulation.get_elevated(), simulation.find_tower, simulation.get_soldiers().find,
        origin_id, destination_id, mode, list(soldier_ids),
    )
    now = simulation.get_time()
    for soldier in request.soldiers:
        request.tower.reserve(soldier.get_id())
    left_towers = [tower_id for tower_id in (depart_soldier(simulation, soldier)
                                             for soldier in request.soldiers) if tower_id]

    trip = Trip(simulation.get_ids().next("trip"), request.mode, request.soldiers,
                request.origin, request.destination, request.route)
    launch_trip(simulation, trip, now)
    simulation.get_log().record(LogEntry(now, LogKind.TRANSPORT_ORDERED, {
        "trip_id": trip.get_id(),
        "mode": request.mode.value,
        "soldier_ids": [soldier.get_id() for soldier in request.soldiers],
        "origin": request.origin.get_id(),
        "destination": request.destination.get_id(),
        "route": [vertex.get_id() for vertex in request.route.vertices],
        "travel_time": request.route.cost,
        "arrival_time": trip.get_estimated_arrival(),
        "left_towers": left_towers,
    }))
    return trip
