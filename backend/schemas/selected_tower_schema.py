from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.torre.planificacion.selected_tower import SelectedTower
else:
    from core.torre.planificacion.selected_tower import SelectedTower


class SelectedTowerResponse(BaseModel):
    """API representation of a chosen tower.

    Attributes:
        vertex_id: GE position of the tower.
        order: position in which it was chosen (1 = first).
        score: S(p) when it was chosen.
        tree_distance: D_T(B, p), time from the base following the tree.
        surveillance_radius: R_V of the position.
        height: tower height z.
        new_coverage_length: C(p), corridor length it covered first.
        new_corridor_ids: corridors it covered for the first time.
        watched_corridor_ids: every corridor within its radius.
    """

    vertex_id: str
    order: int
    score: float
    tree_distance: float
    surveillance_radius: Optional[float]
    height: Optional[float]
    new_coverage_length: float
    new_corridor_ids: list[str]
    watched_corridor_ids: list[str]

    @classmethod
    def from_entity(cls, tower: SelectedTower) -> "SelectedTowerResponse":
        """Build the response from a core selected tower.

        Receives:
            tower: SelectedTower of the plan.
        Returns:
            SelectedTowerResponse: serializable representation.
        """
        return cls(
            vertex_id=tower.vertex.get_id(),
            order=tower.order,
            score=tower.score,
            tree_distance=tower.tree_distance,
            surveillance_radius=tower.vertex.get_surveillance_radius(),
            height=tower.vertex.get_height(),
            new_coverage_length=tower.new_coverage_length,
            new_corridor_ids=[corridor.get_id() for corridor in tower.new_corridors],
            watched_corridor_ids=[corridor.get_id() for corridor in tower.watched_corridors],
        )
