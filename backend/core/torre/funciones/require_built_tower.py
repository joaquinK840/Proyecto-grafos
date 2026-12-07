def require_built_tower(find_tower, tower_id: str, error_type: type):
    """Return the built tower of a destination or reject the operation.

    Receives:
        find_tower: function id -> built Tower or None (``Simulation.find_tower``).
        tower_id: GE vertex chosen as destination.
        error_type: exception to raise (``TransportRejectedError`` or
            ``FlightRejectedError``), so each operation keeps its own error.
    Returns:
        Tower: the tower built on that vertex.
    How it works:
        Soldiers are only sent to built towers: ground transports (point 7)
        and flights (point 9) share this single rule, so both reject a
        transit point, a heliport, the base or a free candidate with the
        same message. O(T) for T towers.
    Raises:
        error_type: if no tower stands on ``tower_id``.
    """
    tower = find_tower(tower_id)
    if tower is None:
        raise error_type(f"destination {tower_id} is not a built tower")
    return tower
