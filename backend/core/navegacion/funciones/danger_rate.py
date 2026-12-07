if __package__.startswith("backend."):
    from ...combate.funciones.soldier_reaches import soldier_reaches
else:
    from core.combate.funciones.soldier_reaches import soldier_reaches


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
        Reuses the combat range rule ``soldier_reaches``.
        Complexity O(S) for S stationed soldiers.
    """
    total = 0.0
    for tower in towers:
        for soldier in tower.get_occupants():
            if soldier_reaches(tower, soldier, point, beta):
                stats = soldier.get_stats()
                total += stats.damage * stats.attack_frequency
    return total
