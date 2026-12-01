from fastapi import APIRouter

if __package__.startswith("backend."):
    from ..repository.scenario_repository import scenario_repository
    from ..schemas.tower_plan_schema import TowerPlanResponse
    from ..service.tower_planning.tower_planning import TowerPlanningService
else:
    from repository.scenario_repository import scenario_repository
    from schemas.tower_plan_schema import TowerPlanResponse
    from service.tower_planning.tower_planning import TowerPlanningService


router = APIRouter(prefix="/api/scenarios", tags=["tower planning"])
tower_planning_service = TowerPlanningService(scenario_repository)


@router.get("/current/tower-plan", response_model=TowerPlanResponse)
def get_current_tower_plan():
    """Return the MST and coverage-based tower plan for the loaded scenario."""
    return TowerPlanResponse.from_domain(tower_planning_service.get_plan())
