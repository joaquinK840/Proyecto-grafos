if __package__.startswith("backend."):
    from ...combate.funciones.effective_range import effective_range
    from ...combate.funciones.is_in_range import is_in_range
else:
    from core.combate.funciones.effective_range import effective_range
    from core.combate.funciones.is_in_range import is_in_range


def danger_rate(point: tuple, towers, beta: float) -> float:
    """Estimated damage rate at a point of the plane (point 6).

    Receives:
        point: (x, y) of the position q.
        towers: built towers; their occupants are the active defenses
            (soldiers in transit are not in any tower, so they never count).
        beta: β of the scenario, for the effective range.
    Returns:
        float: D(q) = Σ d_s · f_s over every soldier s whose effective range
        R_ef = R_base · (1 + β · z) reaches q.
    How it works:
        Each soldier adds its damage per attack times its frequency once,
        so the artillery counts a single time even if its real attack hits
        several machines. Whether the soldier is in cooldown does not
        matter: D(q) is a rate (damage per second), not the next shot.
        Reuses the combat functions ``effective_range`` and ``is_in_range``.
        Complexity O(S) for S stationed soldiers.
    """
    total = 0.0
    for tower in towers:
        for soldier in tower.get_occupants():
            stats = soldier.get_stats()
            reach = effective_range(stats.base_range, tower.get_height(), beta)
            if is_in_range(tower.get_position(), point, reach):
                total += stats.damage * stats.attack_frequency
    return total
