from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..domain.scenario_summary import ScenarioSummary
else:
    from domain.scenario_summary import ScenarioSummary


class ScenarioLoadResponse(BaseModel):
    """API response after loading a scenario."""

    name: str
    ge_vertex_count: int
    ge_edge_count: int
    gm_vertex_count: int
    gm_edge_count: int
    base_id: str
    entry_id: str
    exit_id: str
    shortest_maze_time: float
    shortest_maze_route: list[str]
    shortest_maze_route_edges: list[str]

    @classmethod
    def from_summary(cls, summary: ScenarioSummary) -> "ScenarioLoadResponse":
        """Build the response from the domain summary.

        Receives:
            summary: ScenarioSummary produced by the scenario service.
        Returns:
            ScenarioLoadResponse: serializable representation.
        """
        return cls(
            name=summary.name,
            ge_vertex_count=summary.ge_vertex_count,
            ge_edge_count=summary.ge_edge_count,
            gm_vertex_count=summary.gm_vertex_count,
            gm_edge_count=summary.gm_edge_count,
            base_id=summary.base_id,
            entry_id=summary.entry_id,
            exit_id=summary.exit_id,
            shortest_maze_time=summary.shortest_maze_time,
            shortest_maze_route=list(summary.shortest_maze_route),
            shortest_maze_route_edges=list(summary.shortest_maze_route_edges),
        )
