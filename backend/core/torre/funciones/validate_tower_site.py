if __package__.startswith("backend."):
    from ..tower_errors import TowerPlacementError
    from ..tower_settings import TowerSettings
else:
    from core.torre.tower_errors import TowerPlacementError
    from core.torre.tower_settings import TowerSettings


def validate_tower_site(elevated, towers: list, settings: TowerSettings, vertex_id: str):
    """Check that a tower can be built on a GE position.

    Receives:
        elevated: GraphGE of the confrontation (its own copy).
        towers: towers already built.
        settings: TowerSettings (limit K).
        vertex_id: position chosen by the player.
    Returns:
        VertexGE: the position, taken from the confrontation's GE so the
        tower stands on the same vertex the soldiers and bridges use.
    How it works:
        Runs every check before anything changes: the vertex exists, it is
        a tower candidate (it has R_V and height), no tower stands there
        yet and fewer than K towers are built. O(T) for T towers.
    Raises:
        VertexNotFoundError: if the position does not exist.
        TowerPlacementError: if any other check fails (with the reason).
    """
    vertex = elevated.get_vertex(vertex_id)
    if not vertex.is_tower_candidate():
        raise TowerPlacementError(f"position {vertex_id} is not a tower candidate")
    if any(tower.get_id() == vertex_id for tower in towers):
        raise TowerPlacementError(f"a tower already stands on {vertex_id}")
    if len(towers) >= settings.limit:
        raise TowerPlacementError(f"the tower limit ({settings.limit}) was reached")
    return vertex