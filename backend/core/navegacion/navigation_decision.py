from dataclasses import dataclass


@dataclass(frozen=True)
class NavigationDecision:
    """Immutable record of the convoy decision at an intersection.

    It is what the interface uses to explain why the convoy moved
    (point 13).

    Attributes:
        from_vertex: id of the intersection where the decision was taken.
        edge: EdgeGM chosen as next corridor.
        next_vertex: id of the intersection at the end of that corridor.
        route: ids of the whole planned route, from ``from_vertex`` to the
            exit (only its first corridor is actually travelled).
        route_cost: total weight of that route, Σ w(e).
        backtrack_avoided: True when the best route went straight back to
            the previous intersection and a different first move was used.
        forced_backtrack: True when every option went back, so the first
            one in the navigation order was taken.
    """

    from_vertex: str
    edge: object
    next_vertex: str
    route: tuple
    route_cost: float
    backtrack_avoided: bool
    forced_backtrack: bool
