if __package__.startswith("backend."):
    from .danger_rate import danger_rate
else:
    from core.navegacion.funciones.danger_rate import danger_rate


def corridor_danger(edge, towers, beta: float) -> float:
    """Potential damage of crossing a GM corridor (point 6).

    Receives:
        edge: EdgeGM to evaluate.
        towers: built towers with their stationed soldiers.
        beta: β of the scenario.
    Returns:
        float: P(e) = mean(D(start), D(midpoint), D(end)) · t(e).
    How it works:
        Evaluates the damage rate at the two ends and the midpoint of the
        corridor (``EdgeGM.get_midpoint``), averages the three values and
        multiplies by the travel time t(e) = l(e) / v(e): the longer the
        convoy stays exposed, the more damage it can receive.
    """
    points = (
        edge.get_v1().get_coordinates(),
        edge.get_midpoint(),
        edge.get_v2().get_coordinates(),
    )
    average = sum(danger_rate(point, towers, beta) for point in points) / len(points)
    return average * edge.get_travel_time()
