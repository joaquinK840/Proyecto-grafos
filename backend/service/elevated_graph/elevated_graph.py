if __package__.startswith("backend."):
    from ...core.arista.GE.travel_mode import TravelMode
    from ...core.grafo.MST.spanning_tree import SpanningTree
    from ...core.torre.planificacion.tower_plan import TowerPlan
    from ...domain.graph_kind import GraphKind
    from ...repository.scenario_repository import ScenarioRepository, scenario_repository
    from ..graph.funciones.get_graph import get_graph
    from .funciones.build_spanning_tree import build_spanning_tree
    from .funciones.plan_towers import plan_towers
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.grafo.MST.spanning_tree import SpanningTree
    from core.torre.planificacion.tower_plan import TowerPlan
    from domain.graph_kind import GraphKind
    from repository.scenario_repository import ScenarioRepository, scenario_repository
    from service.graph.funciones.get_graph import get_graph
    from service.elevated_graph.funciones.build_spanning_tree import build_spanning_tree
    from service.elevated_graph.funciones.plan_towers import plan_towers


class ElevatedGraphService:
    """Facade for the operations that only make sense on GE.

    It contains no logic: each method delegates to a function in
    ``service/elevated_graph/funciones``. Future GE use cases (tower
    selection, soldier transport) belong here too.
    """

    def __init__(self, repository: ScenarioRepository):
        """Create the service.

        Receives:
            repository: storage of the current scenario.
        Returns:
            None.
        """
        self._repository = repository

    def spanning_tree(self, mode: TravelMode = TravelMode.FOOT) -> SpanningTree:
        """Return the minimum spanning tree of GE rooted at the base.

        Receives:
            mode: transport mode used as weight (FOOT by default).
        Returns:
            SpanningTree: tree of the base's component.
        How it works:
            Reuses ``service/graph/funciones/get_graph`` to read GE from the
            repository and delegates to ``build_spanning_tree``.
        Raises:
            ScenarioNotLoadedError: if no scenario has been loaded.
        """
        return build_spanning_tree(get_graph(self._repository, GraphKind.GE), mode)

    def plan_towers(self) -> TowerPlan:
        """Plan where to build the towers of the loaded scenario.

        Receives: nothing.
        Returns:
            TowerPlan: tree T_E, chosen towers and corridor coverage.
        How it works:
            Delegates to ``funciones.plan_towers`` with the current
            scenario (it needs GE, GM and the parameters K and D0).
        Raises:
            ScenarioNotLoadedError: if no scenario has been loaded.
        """
        return plan_towers(self._repository.get_current())


elevated_graph_service = ElevatedGraphService(scenario_repository)
