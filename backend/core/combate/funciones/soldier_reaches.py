if __package__.startswith("backend."):
    from .is_in_range import is_in_range
    from .soldier_reach import soldier_reach
else:
    from core.combate.funciones.is_in_range import is_in_range
    from core.combate.funciones.soldier_reach import soldier_reach


def soldier_reaches(tower, soldier, point: tuple, beta: float) -> bool:
    """Tell whether a stationed soldier reaches a point of the plane.

    Receives:
        tower: Tower where the soldier is.
        soldier: Soldier stationed there.
        point: (x, y) to check (the convoy, or a corridor point).
        beta: β of the scenario.
    Returns:
        bool: True if the horizontal distance tower-point is within R_ef.
    How it works:
        The single range rule of the project, shared by the combat (point
        5), the danger estimation (point 6) and the API view, so the
        interface shows exactly what the combat decides.
    """
    return is_in_range(tower.get_position(), point, soldier_reach(tower, soldier, beta))
