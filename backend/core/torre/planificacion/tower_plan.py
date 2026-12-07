if __package__.startswith("backend."):
    from ...grafo.MST.spanning_tree import SpanningTree
    from .funciones.total_length import total_length
else:
    from core.grafo.MST.spanning_tree import SpanningTree
    from core.torre.planificacion.funciones.total_length import total_length


class TowerPlan:
    """Result of the tower selection (point 4 of the project statement).

    Keeps everything that must be shown after planning: the minimum
    spanning tree T_E, the chosen towers in order, the watched corridors and
    the total coverage. It is a read-only result: it never modifies the
    graphs.
    """

    def __init__(self, tree: SpanningTree, towers: list, corridors: list,
                 tower_limit: int, reference_time: float):
        """Create the plan.

        Receives:
            tree: MST T_E rooted at the base used to compute D_T.
            towers: SelectedTower list, in the order they were chosen.
            corridors: every GM corridor considered.
            tower_limit: K, maximum number of towers allowed.
            reference_time: D0 used in the score.
        Returns:
            None.
        How it works:
            Indexes which tower covered each corridor for the first time
            ({corridor_id: SelectedTower}) so coverage queries are O(1).
        """
        self._tree = tree
        self._towers = list(towers)
        self._corridors = list(corridors)
        self._tower_limit = tower_limit
        self._reference_time = reference_time
        self._covered_by = {
            corridor.get_id(): tower
            for tower in self._towers
            for corridor in tower.new_corridors
        }

    def get_tree(self) -> SpanningTree:
        """Return the minimum spanning tree used for the planning.

        Receives: nothing.
        Returns:
            SpanningTree: T_E rooted at the base.
        """
        return self._tree

    def get_towers(self) -> list:
        """Return the chosen towers.

        Receives: nothing.
        Returns:
            list[SelectedTower]: in the order they were chosen.
        """
        return list(self._towers)

    def get_tower_ids(self) -> list:
        """Return the positions of the chosen towers.

        Receives: nothing.
        Returns:
            list[str]: GE ids in the order they were chosen (the suggestion
            shown to the player during a confrontation).
        """
        return [selected.vertex.get_id() for selected in self._towers]

    def get_tower_limit(self) -> int:
        """Return K, the maximum number of towers.

        Receives: nothing.
        Returns:
            int: K.
        """
        return self._tower_limit

    def get_reference_time(self) -> float:
        """Return D0, the reference time of the score.

        Receives: nothing.
        Returns:
            float: D0.
        """
        return self._reference_time

    def is_covered(self, corridor_id: str) -> bool:
        """Tell whether a corridor is watched by at least one chosen tower.

        Receives:
            corridor_id: identifier of a GM corridor.
        Returns:
            bool: True if some chosen tower watches it.
        """
        return corridor_id in self._covered_by

    def get_covered_corridors(self) -> list:
        """Return the corridors watched by the chosen towers.

        Receives: nothing.
        Returns:
            list: GM corridors in their original order.
        """
        return [corridor for corridor in self._corridors if self.is_covered(corridor.get_id())]

    def get_uncovered_corridors(self) -> list:
        """Return the corridors no chosen tower watches.

        Receives: nothing.
        Returns:
            list: GM corridors in their original order.
        """
        return [corridor for corridor in self._corridors if not self.is_covered(corridor.get_id())]

    def get_covered_length(self) -> float:
        """Return the total length of the watched corridors.

        Receives: nothing.
        Returns:
            float: sum of l(e) of the covered corridors (each counted once).
        """
        return total_length(self.get_covered_corridors())

    def get_total_length(self) -> float:
        """Return the total length of every corridor.

        Receives: nothing.
        Returns:
            float: sum of l(e) of all the corridors considered.
        """
        return total_length(self._corridors)

    def get_coverage_ratio(self) -> float:
        """Return the fraction of corridor length that is watched.

        Receives: nothing.
        Returns:
            float: covered length / total length, between 0 and 1 (0 when
            there are no corridors).
        """
        total = self.get_total_length()
        return self.get_covered_length() / total if total else 0.0
