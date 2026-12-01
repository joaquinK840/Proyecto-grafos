from dataclasses import dataclass

from ..core.grafo.spanning_tree_result import SpanningTreeResult


@dataclass(frozen=True)
class TowerSelection:
    """A selected tower and the corridors it newly covers."""

    vertex_id: str
    access_time: float
    score: float
    newly_covered_corridor_ids: tuple[str, ...]


@dataclass(frozen=True)
class TowerPlan:
    """Defensive plan derived from GE's tree and GM corridor coverage."""

    tree: SpanningTreeResult
    selected_towers: tuple[TowerSelection, ...]
    covered_corridor_ids: tuple[str, ...]
    covered_total_length: float
