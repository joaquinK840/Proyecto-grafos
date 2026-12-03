if __package__.startswith("backend."):
    from ...arista.GE.travel_mode import TravelMode
    from ..transport_capacity import get_transport_capacity
    from ..transport_errors import TransportRejectedError
    from ..transport_request import TransportRequest
    from .find_ground_route import find_ground_route
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.traslado.transport_capacity import get_transport_capacity
    from core.traslado.transport_errors import TransportRejectedError
    from core.traslado.transport_request import TransportRequest
    from core.traslado.funciones.find_ground_route import find_ground_route


def validate_transport_request(elevated, towers: list, soldiers: dict, origin_id: str,
                               destination_id: str, mode, soldier_ids: list) -> TransportRequest:
    """Check a ground transport request before accepting it (point 7).

    Receives:
        elevated: GraphGE where the soldiers move.
        towers: built Tower list (to know whether the destination is one).
        soldiers: {soldier_id: Soldier} with every bought soldier.
        origin_id: GE vertex where the soldiers are.
        destination_id: GE vertex where they must go.
        mode: TravelMode of the operation.
        soldier_ids: soldiers to move.
    Returns:
        TransportRequest: the validated request, ready to execute.
    How it works:
        Runs EVERY check before anything is modified, so a failed request
        never changes the state ("si falla una comprobación no se
        modificará el estado"):
          1. valid mode and 1..capacity soldiers without repetitions
             (on foot 1, by motorcycle 1 or 2);
          2. origin and destination exist in GE and are different;
          3. every soldier exists, is not in transit and is present at the
             origin (availability);
          4. a route exists for that mode through available edges;
          5. if the destination is a built tower, its free capacity
             (occupants + confirmed reservations) fits all the soldiers.
        Complexity O(n + T + (V + E) log V) for n soldiers and T towers.
    Raises:
        TransportRejectedError: with the reason of the first failed check.
    """
    if not isinstance(mode, TravelMode):
        raise TransportRejectedError("unknown transport mode")
    capacity = get_transport_capacity(mode)
    if not 1 <= len(soldier_ids) <= capacity:
        raise TransportRejectedError(
            f"{mode.value} moves between 1 and {capacity} soldiers per operation, "
            f"{len(soldier_ids)} requested"
        )
    if len(set(soldier_ids)) != len(soldier_ids):
        raise TransportRejectedError("a soldier is repeated in the request")

    for vertex_id, role in ((origin_id, "origin"), (destination_id, "destination")):
        if not elevated.has_vertex(vertex_id):
            raise TransportRejectedError(f"{role} {vertex_id} does not exist in GE")
    if origin_id == destination_id:
        raise TransportRejectedError("origin and destination must be different")

    moving = []
    for soldier_id in soldier_ids:
        soldier = soldiers.get(soldier_id)
        if soldier is None:
            raise TransportRejectedError(f"soldier {soldier_id} does not exist")
        if not soldier.is_available():
            raise TransportRejectedError(f"soldier {soldier_id} is already in transit")
        if soldier.get_location_id() != origin_id:
            raise TransportRejectedError(
                f"soldier {soldier_id} is at {soldier.get_location_id()}, not at {origin_id}"
            )
        moving.append(soldier)

    route = find_ground_route(elevated, origin_id, destination_id, mode)
    if route is None:
        raise TransportRejectedError(
            f"no {mode.value} route from {origin_id} to {destination_id}"
        )

    tower = next((built for built in towers if built.get_id() == destination_id), None)
    if tower is not None and tower.free_capacity() < len(moving):
        raise TransportRejectedError(
            f"tower {destination_id} has {tower.free_capacity()} free places "
            f"(occupants + reservations), {len(moving)} needed"
        )

    return TransportRequest(
        mode=mode,
        origin=elevated.get_vertex(origin_id),
        destination=elevated.get_vertex(destination_id),
        soldiers=moving,
        tower=tower,
        route=route,
    )
