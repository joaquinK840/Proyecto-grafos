if __package__.startswith("backend."):
    from ...convoy.convoy_status import ConvoyStatus
    from ..navigation_decision import NavigationDecision
    from .build_danger_weights import build_danger_weights
    from .choose_next_corridor import choose_next_corridor
else:
    from core.convoy.convoy_status import ConvoyStatus
    from core.navegacion.navigation_decision import NavigationDecision
    from core.navegacion.funciones.build_danger_weights import build_danger_weights
    from core.navegacion.funciones.choose_next_corridor import choose_next_corridor


def plan_next_move(convoy, corridors, exit_vertex, towers, alpha: float,
                   beta: float) -> NavigationDecision:
    """Full reactive decision of the convoy at an intersection (point 6).

    Receives:
        convoy: Convoy stopped at an intersection.
        corridors: every EdgeGM of the maze.
        exit_vertex: VertexGM of the exit.
        towers: built towers with the defenses active right now.
        alpha: α of the scenario (``parameters.danger_alpha``).
        beta: β of the scenario (``parameters.height_beta``).
    Returns:
        NavigationDecision: the corridor to travel next and why.
    How it works:
        Recomputes w(e) = t(e) + α · P(e) with the current defenses
        (``build_danger_weights``) and chooses with the anti-backtracking
        rule (``choose_next_corridor``). The logical clock (point 11) calls
        it at every intersection and then ``convoy.start_corridor``.
    Raises:
        ValueError: if the convoy is inside a corridor (it cannot change
            direction there) or already at the exit.
        GraphValidationError: if the exit cannot be reached.
    """
    if convoy.get_status() is not ConvoyStatus.AT_VERTEX:
        raise ValueError("the convoy only decides at intersections")
    weights = build_danger_weights(corridors, towers, alpha, beta)
    return choose_next_corridor(
        convoy.get_current_vertex(), convoy.get_previous_vertex(), exit_vertex, weights,
    )
