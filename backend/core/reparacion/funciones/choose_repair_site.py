if __package__.startswith("backend."):
    from ...arista.GE.travel_mode import TravelMode
    from ...traslado.funciones.find_ground_route import find_ground_route
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.traslado.funciones.find_ground_route import find_ground_route


def choose_repair_site(elevated, bridge, base_id: str):
    """Choose the end of a destroyed bridge where the crew will work.

    Receives:
        elevated: GraphGE of the confrontation.
        bridge: destroyed EdgeGE.
        base_id: GE base, where the crew leaves from.
    Returns:
        tuple[VertexGE, Optional[PathResult]] | None: the chosen end and the
        walking route from the base (None when the end IS the base), or
        None if no end can be reached on foot right now.
    How it works:
        Engineers only walk, so each end is searched with the foot time
        (``find_ground_route``, the single Dijkstra). The destroyed bridge
        is not available, so a route never crosses it. The end with the
        smallest time wins; ties by vertex id. Complexity
        O((V + E) log V) per end.
    """
    options = []
    for site in sorted(bridge.get_endpoints(), key=lambda vertex: vertex.get_id()):
        if site.get_id() == base_id:
            options.append((0.0, site.get_id(), site, None))
            continue
        route = find_ground_route(elevated, base_id, site.get_id(), TravelMode.FOOT)
        if route is not None:
            options.append((route.cost, site.get_id(), site, route))
    if not options:
        return None
    _, _, site, route = min(options, key=lambda option: (option[0], option[1]))
    return site, route
