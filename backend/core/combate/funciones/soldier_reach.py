if __package__.startswith("backend."):
    from .effective_range import effective_range
else:
    from core.combate.funciones.effective_range import effective_range


def soldier_reach(tower, soldier, beta: float) -> float:
    """Return how far a stationed soldier can attack.

    Receives:
        tower: Tower where the soldier is (it gives the height z).
        soldier: Soldier stationed there.
        beta: β of the scenario.
    Returns:
        float: R_ef = R_base · (1 + β · z) (``effective_range``).
    """
    return effective_range(soldier.get_stats().base_range, tower.get_height(), beta)
