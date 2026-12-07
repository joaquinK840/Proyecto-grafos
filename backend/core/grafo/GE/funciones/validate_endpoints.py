def validate_endpoints(elevated, origin_id: str, destination_id: str, error_type) -> None:
    """Check the origin and destination of a move over GE.

    Receives:
        elevated: GraphGE of the confrontation.
        origin_id: where the soldiers are.
        destination_id: where they must go.
        error_type: exception class of the caller (ground or air rejection).
    Returns:
        None.
    How it works:
        Shared by the ground transport and the flights: both positions must
        exist in GE ("se comprobará la existencia del origen y destino") and
        be different. O(1).
    Raises:
        error_type: if a position does not exist or both are the same.
    """
    for vertex_id, role in ((origin_id, "origin"), (destination_id, "destination")):
        if not elevated.has_vertex(vertex_id):
            raise error_type(f"{role} {vertex_id} does not exist in GE")
    if origin_id == destination_id:
        raise error_type("origin and destination must be different")
