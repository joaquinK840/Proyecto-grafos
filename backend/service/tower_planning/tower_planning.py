if __package__.startswith("backend."):
    from ...repository.scenario_repository import ScenarioRepository
    from ...domain.tower_plan import TowerPlan
    from .funciones.build_tower_plan import build_tower_plan
else:
    from repository.scenario_repository import ScenarioRepository
    from domain.tower_plan import TowerPlan
    from service.tower_planning.funciones.build_tower_plan import build_tower_plan


class TowerPlanningService:
    """Facade for defensive planning use cases."""

    def __init__(self, repository: ScenarioRepository):
        self._repository = repository

    def get_plan(self) -> TowerPlan:
        """Build a plan for the currently loaded scenario."""
        return build_tower_plan(self._repository.get_current())
