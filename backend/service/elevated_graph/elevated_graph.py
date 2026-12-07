if __package__.startswith("backend."):
    from ...core.arista.GE.travel_mode import TravelMode
    from ...core.grafo.MST.spanning_tree import SpanningTree
    from ...core.torre.planificacion.tower_plan import TowerPlan
    from ...repository.scenario_repository import ScenarioRepository, scenario_repository
    from .funciones.build_spanning_tree import build_spanning_tree
    from .funciones.plan_towers import plan_towers
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.grafo.MST.spanning_tree import SpanningTree
    from core.torre.planificacion.tower_plan import TowerPlan
    from repository.scenario_repository import ScenarioRepository, scenario_repository
    from service.elevated_graph.funciones.build_spanning_tree import build_spanning_tree
    from service.elevated_graph.funciones.plan_towers import plan_towers


class ElevatedGraphService:
    """Facade for the operations that only make sense on GE.

    It contains no logic: each method takes the loaded scenario from its
    repository and delegates to a function in ``service/elevated_graph/
    funciones``. Other services that need these operations (the simulation
    plans its towers here) receive this facade instead of importing its
    functions.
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
            Delegates to ``build_spanning_tree`` with the GE of the loaded
            scenario.
        Raises:
            ScenarioNotLoadedError: if no scenario has been loaded.
        """
        return build_spanning_tree(self._repository.get_current().get_ge(), mode)

    def plan_towers(self, elevated=None) -> TowerPlan:
        """Plan where to build the towers of the loaded scenario.

        Receives:
            elevated: optional GraphGE to plan on (a confrontation passes its
                own copy); by default the scenario GE.
        Returns:
            TowerPlan: tree T_E, chosen towers and corridor coverage.
        How it works:
            Delegates to ``funciones.plan_towers`` with the current scenario
            (it needs GE, GM and the parameters K and D0).
        Raises:
            ScenarioNotLoadedError: if no scenario has been loaded.
        """
        return plan_towers(self._repository.get_current(), elevated)


elevated_graph_service = ElevatedGraphService(scenario_repository)
