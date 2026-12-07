from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.torre.planificacion.planning_mode import PLANNING_MODE
    from ..core.torre.planificacion.tower_plan import TowerPlan
    from .selected_tower_schema import SelectedTowerResponse
    from .spanning_tree_schema import SpanningTreeResponse
else:
    from core.torre.planificacion.planning_mode import PLANNING_MODE
    from core.torre.planificacion.tower_plan import TowerPlan
    from schemas.selected_tower_schema import SelectedTowerResponse
    from schemas.spanning_tree_schema import SpanningTreeResponse


class TowerPlanResponse(BaseModel):
    """API representation of the tower planning (point 4).

    Shows what the project statement requires: the tree, the chosen towers,
    the watched corridors and the total coverage.

    Attributes:
        tower_limit: K, maximum number of towers.
        reference_time: D0 used in the score.
        towers: chosen towers in order.
        covered_corridor_ids / uncovered_corridor_ids: GM corridors watched
            or not by the chosen towers.
        covered_length / total_length: corridor length watched / existing.
        coverage_ratio: covered_length / total_length (0 to 1).
        tree: minimum spanning tree T_E (foot time) used for D_T.
    """

    tower_limit: int
    reference_time: float
    towers: list[SelectedTowerResponse]
    covered_corridor_ids: list[str]
    uncovered_corridor_ids: list[str]
    covered_length: float
    total_length: float
    coverage_ratio: float
    tree: SpanningTreeResponse

    @classmethod
    def from_entity(cls, plan: TowerPlan, graph_vertices: list) -> "TowerPlanResponse":
        """Build the response from a core tower plan.

        Receives:
            plan: TowerPlan of the loaded scenario.
            graph_vertices: every GE vertex, to report the positions outside
                the base's component inside the tree section.
        Returns:
            TowerPlanResponse: serializable representation.
        """
        return cls(
            tower_limit=plan.get_tower_limit(),
            reference_time=plan.get_reference_time(),
            towers=[SelectedTowerResponse.from_entity(tower) for tower in plan.get_towers()],
            covered_corridor_ids=[corridor.get_id() for corridor in plan.get_covered_corridors()],
            uncovered_corridor_ids=[corridor.get_id() for corridor in plan.get_uncovered_corridors()],
            covered_length=plan.get_covered_length(),
            total_length=plan.get_total_length(),
            coverage_ratio=plan.get_coverage_ratio(),
            tree=SpanningTreeResponse.from_entity(plan.get_tree(), PLANNING_MODE, graph_vertices),
        )
