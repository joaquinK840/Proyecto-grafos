if __package__.startswith("backend."):
    from ..tower import Tower
    from ..planificacion.tower_plan import TowerPlan
else:
    from core.torre.tower import Tower
    from core.torre.planificacion.tower_plan import TowerPlan


def build_towers(plan: TowerPlan) -> list:
    """Build the towers of the confrontation from the planning result.

    Receives:
        plan: TowerPlan computed before the confrontation.
    Returns:
        list[Tower]: one empty tower per chosen position, in choice order.
    How it works:
        Towers only come from the plan, so they are exactly the chosen
        positions and cannot be relocated afterwards (point 4).
    """
    return [Tower(selected.vertex) for selected in plan.get_towers()]
