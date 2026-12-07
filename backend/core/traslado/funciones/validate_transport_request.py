if __package__.startswith("backend."):
    from ...grafo.GE.funciones.validate_endpoints import validate_endpoints
    from ...torre.funciones.require_built_tower import require_built_tower
    from ...tropa.funciones.collect_soldiers_at import collect_soldiers_at
    from ..transport_capacity import TRANSPORT_CAPACITY
    from ..transport_errors import TransportRejectedError
    from ..transport_request import TransportRequest
    from .find_ground_route import find_ground_route
    from .validate_group_size import validate_group_size
else:
    from core.grafo.GE.funciones.validate_endpoints import validate_endpoints
    from core.torre.funciones.require_built_tower import require_built_tower
    from core.tropa.funciones.collect_soldiers_at import collect_soldiers_at
    from core.traslado.transport_capacity import TRANSPORT_CAPACITY
    from core.traslado.transport_errors import TransportRejectedError
    from core.traslado.transport_request import TransportRequest
    from core.traslado.funciones.find_ground_route import find_ground_route
    from core.traslado.funciones.validate_group_size import validate_group_size


def validate_transport_request(elevated, find_tower, find_soldier, origin_id: str,
                               destination_id: str, mode, soldier_ids: list) -> TransportRequest:
    """Check a ground transport request before accepting it (point 7).

    Receives:
        elevated: GraphGE where the soldiers move.
        find_tower: function id -> built Tower or None.
        find_soldier: function id -> Soldier or None.
        origin_id: GE vertex where the soldiers are.
        destination_id: built tower where they must go.
        mode: TravelMode of the operation.
        soldier_ids: soldiers to move.
    Returns:
        TransportRequest: the validated request, ready to execute.
    How it works:
        Runs EVERY check before anything is modified, so a failed request
        never changes the state ("si falla una comprobación no se
        modificará el estado"):
          1. valid mode and group size (``validate_group_size``: on foot 1,
             by motorcycle 1 or 2, no repetitions);
          2. origin and destination exist and differ (``validate_endpoints``);
          3. the destination is a built tower (``require_built_tower``,
             shared with the flights): soldiers are never left at a transit
             point, a heliport, the base or a free candidate;
          4. every soldier exists, is available and is at the origin
             (``collect_soldiers_at``);
          5. a route exists for that mode through available edges;
          6. the free capacity of the tower (occupants + confirmed
             reservations) fits all the soldiers.
        The structural checks are shared with the flights, so both kinds of
        operation reject the same mistakes with the same messages.
        Complexity O(n + (V + E) log V).
    Raises:
        TransportRejectedError: with the reason of the first failed check.
    """
    if mode not in TRANSPORT_CAPACITY:
        raise TransportRejectedError("unknown transport mode")
    validate_group_size(soldier_ids, TRANSPORT_CAPACITY[mode], mode.value, TransportRejectedError)
    validate_endpoints(elevated, origin_id, destination_id, TransportRejectedError)
    tower = require_built_tower(find_tower, destination_id, TransportRejectedError)
    soldiers = collect_soldiers_at(find_soldier, soldier_ids, origin_id, TransportRejectedError)

    route = find_ground_route(elevated, origin_id, destination_id, mode)
    if route is None:
        raise TransportRejectedError(f"no {mode.value} route from {origin_id} to {destination_id}")

    if tower.free_capacity() < len(soldiers):
        raise TransportRejectedError(
            f"tower {destination_id} has {tower.free_capacity()} free places "
            f"(occupants + reservations), {len(soldiers)} needed"
        )
    return TransportRequest(
        mode=mode,
        origin=elevated.get_vertex(origin_id),
        destination=elevated.get_vertex(destination_id),
        soldiers=soldiers,
        tower=tower,
        route=route,
    )
