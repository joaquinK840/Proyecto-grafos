from fastapi import APIRouter

if __package__.startswith("backend."):
    from ..core.arista.GE.travel_mode import TravelMode
    from ..domain.graph_kind import GraphKind
    from ..schemas.spanning_tree_schema import SpanningTreeResponse
    from ..schemas.tower_plan_schema import TowerPlanResponse
    from ..service.elevated_graph.elevated_graph import elevated_graph_service
    from ..service.graph.graph import graph_service
else:
    from core.arista.GE.travel_mode import TravelMode
    from domain.graph_kind import GraphKind
    from schemas.spanning_tree_schema import SpanningTreeResponse
    from schemas.tower_plan_schema import TowerPlanResponse
    from service.elevated_graph.elevated_graph import elevated_graph_service
    from service.graph.graph import graph_service


router = APIRouter(prefix="/api/graphs/ge", tags=["graph GE"])


@router.get("/spanning-tree", response_model=SpanningTreeResponse)
def get_spanning_tree(mode: TravelMode = TravelMode.FOOT):
    """Return the minimum spanning tree of GE rooted at the base.

    Receives:
        mode: "foot" (default, as the project statement requires) or
            "moto"; selects the edge time used as weight (query string).
    Returns:
        SpanningTreeResponse: tree edges, D_T distances from the base and
        the vertices outside the base's component.
    """
    tree = elevated_graph_service.spanning_tree(mode)
    return SpanningTreeResponse.from_entity(tree, mode, graph_service.get_vertices(GraphKind.GE))


@router.get("/tower-plan", response_model=TowerPlanResponse)
def get_tower_plan():
    """Return the tower planning of the loaded scenario (point 4).

    Receives: nothing (K and D0 come from the scenario parameters).
    Returns:
        TowerPlanResponse: chosen towers in order, watched corridors, total
        coverage and the minimum spanning tree used.
    """
    plan = elevated_graph_service.plan_towers()
    return TowerPlanResponse.from_entity(plan, graph_service.get_vertices(GraphKind.GE))
