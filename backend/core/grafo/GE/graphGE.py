from typing import Callable, Optional

if __package__.startswith("backend."):
    from ..grafoCommon.graph import Graph
    from ..MST.spanning_tree import SpanningTree
    from ...torre.planificacion.tower_plan import TowerPlan
    from ...vertice.GE.vertexGE import VertexGE
    from ...arista.GE.edgeGE import EdgeGE
    from .funciones.find_base import find_base
    from ..MST.funciones.minimum_spanning_tree import minimum_spanning_tree
    from ...torre.planificacion.funciones.select_towers import select_towers
    from ...torre.planificacion.planning_mode import PLANNING_MODE
    from ...arista.GE.funciones.select_ge_weight import select_ge_weight
else:
    from core.grafo.grafoCommon.graph import Graph
    from core.grafo.MST.spanning_tree import SpanningTree
    from core.torre.planificacion.tower_plan import TowerPlan
    from core.vertice.GE.vertexGE import VertexGE
    from core.arista.GE.edgeGE import EdgeGE
    from core.grafo.GE.funciones.find_base import find_base
    from core.grafo.MST.funciones.minimum_spanning_tree import minimum_spanning_tree
    from core.torre.planificacion.funciones.select_towers import select_towers
    from core.torre.planificacion.planning_mode import PLANNING_MODE
    from core.arista.GE.funciones.select_ge_weight import select_ge_weight


class GraphGE(Graph):
    """Elevated graph GE: terrain positions joined by paths and bridges.

    Only accepts VertexGE / EdgeGE elements, adds the global rule "each
    scenario has exactly one base", builds the minimum spanning tree rooted
    at the base and plans the towers. Its own logic lives in
    ``grafo/GE/funciones``; the spanning tree in ``grafo/MST`` and the tower
    planning in ``torre/planificacion``.
    """

    VERTEX_TYPE = VertexGE
    EDGE_TYPE = EdgeGE

    def get_base(self) -> VertexGE:
        """Return the base position.

        Receives: nothing.
        Returns:
            VertexGE: the only vertex whose type is BASE.
        How it works:
            Delegates to ``funciones.find_base``.
        Raises:
            GraphValidationError: if there is not exactly one base.
        """
        return find_base(self.get_vertices())

    def minimum_spanning_tree(
        self,
        weight: Callable[[EdgeGE], Optional[float]] = EdgeGE.get_foot_time,
    ) -> SpanningTree:
        """Build the minimum spanning tree T_E rooted at the base.

        Receives:
            weight: function edge -> number or None. Defaults to the foot
                time, as the project statement requires; any other weight
                (for example ``EdgeGE.get_moto_time``) can be passed.
        Returns:
            SpanningTree: tree of the base's connected component. The graph
            keeps all its edges; the tree is only a reference.
        How it works:
            Delegates to ``grafo/MST/funciones/minimum_spanning_tree`` (Prim)
            with the base as root.
        Raises:
            GraphValidationError: if there is not exactly one base.
        """
        return minimum_spanning_tree(self.get_base(), weight)

    def plan_towers(
        self,
        corridors,
        tower_limit: int,
        reference_time: float,
    ) -> TowerPlan:
        """Choose where to build the towers (point 4).

        Receives:
            corridors: GM corridors the towers must watch.
            tower_limit: K, maximum number of towers (> 0).
            reference_time: D0 (> 0) of the score S(p).
        Returns:
            TowerPlan: tree, chosen towers in order and coverage.
        How it works:
            Builds the minimum spanning tree T_E rooted at the base,
            weighted by the time of ``PLANNING_MODE`` (on foot), and
            delegates the greedy selection to
            ``torre/planificacion/funciones/select_towers``.
        Raises:
            GraphValidationError: if there is not exactly one base.
            TypeError / ValueError: if K or D0 are invalid.
        """
        return select_towers(self.minimum_spanning_tree(select_ge_weight(PLANNING_MODE)), corridors,
                             tower_limit, reference_time)

    def validate(self) -> None:
        """Check the GE global rules.

        Receives: nothing.
        Returns:
            None.
        How it works:
            Requires exactly one base (through ``get_base``). Per-vertex and
            per-edge rules were already checked by their constructors.
        Raises:
            GraphValidationError: if a rule is broken.
        """
        self.get_base()
