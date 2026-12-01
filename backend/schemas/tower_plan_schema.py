from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..domain.tower_plan import TowerPlan
else:
    from domain.tower_plan import TowerPlan


class TowerSelectionResponse(BaseModel):
    vertex_id: str
    access_time: float
    score: float
    newly_covered_corridor_ids: list[str]


class TowerPlanResponse(BaseModel):
    tree_vertex_ids: list[str]
    tree_edge_ids: list[str]
    access_times: dict[str, float]
    selected_towers: list[TowerSelectionResponse]
    covered_corridor_ids: list[str]
    covered_total_length: float

    @classmethod
    def from_domain(cls, plan: TowerPlan) -> "TowerPlanResponse":
        return cls(
            tree_vertex_ids=list(plan.tree.vertex_ids),
            tree_edge_ids=list(plan.tree.edge_ids),
            access_times=dict(plan.tree.access_times),
            selected_towers=[
                TowerSelectionResponse(
                    vertex_id=tower.vertex_id,
                    access_time=tower.access_time,
                    score=tower.score,
                    newly_covered_corridor_ids=list(
                        tower.newly_covered_corridor_ids
                    ),
                )
                for tower in plan.selected_towers
            ],
            covered_corridor_ids=list(plan.covered_corridor_ids),
            covered_total_length=plan.covered_total_length,
        )
