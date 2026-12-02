if __package__.startswith("backend."):
    from .corridor_danger import corridor_danger
    from ....utils.number_validator import validate_non_negative
else:
    from core.navegacion.funciones.corridor_danger import corridor_danger
    from utils.number_validator import validate_non_negative


def build_danger_weights(corridors, towers, alpha: float, beta: float) -> dict:
    """Compute the routing weight of every corridor with the current defenses.

    Receives:
        corridors: every EdgeGM of the maze.
        towers: built towers with their stationed soldiers.
        alpha: α >= 0, turns the estimated damage into an equivalent time
            penalty (``parameters.danger_alpha``).
        beta: β of the scenario (``parameters.height_beta``).
    Returns:
        dict: {edge_id: w(e)} with w(e) = t(e) + α · P(e).
    How it works:
        Evaluates every corridor once per decision, so Dijkstra later reads
        each weight in O(1) instead of recomputing the danger every time it
        relaxes an edge. With α = 0, or without defenses, w(e) = t(e) and
        the convoy simply takes the fastest route. Complexity O(M · S) for
        M corridors and S stationed soldiers.
    Raises:
        TypeError / ValueError: if α is negative or not a number.
    """
    factor = validate_non_negative(alpha, "alpha")
    return {
        edge.get_id(): edge.get_travel_time() + factor * corridor_danger(edge, towers, beta)
        for edge in corridors
    }
