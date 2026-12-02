from dataclasses import dataclass


@dataclass(frozen=True)
class SelectedTower:
    """Immutable record of a tower chosen by the tower selection.

    Attributes:
        vertex: GE tower candidate (VertexGE) where the tower is placed.
        order: 1-based position in which it was chosen.
        score: S(p) = C(p) / (1 + D_T(B, p) / D0) at the moment it was chosen.
        tree_distance: D_T(B, p), weight from the base following the MST.
        new_coverage_length: C(p), total length of the corridors it covered
            for the first time.
        new_corridors: GM corridors it covered for the first time (they
            were still uncovered when it was chosen).
        watched_corridors: every GM corridor within its surveillance radius,
            including the ones already covered by previous towers.
    """

    vertex: object
    order: int
    score: float
    tree_distance: float
    new_coverage_length: float
    new_corridors: tuple
    watched_corridors: tuple
