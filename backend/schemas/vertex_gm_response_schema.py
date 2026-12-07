from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.vertice.GM.maze_vertex_role import MazeVertexRole
    from ..core.vertice.GM.vertexGM import VertexGM
else:
    from core.vertice.GM.maze_vertex_role import MazeVertexRole
    from core.vertice.GM.vertexGM import VertexGM


class VertexGMResponse(BaseModel):
    """API representation of a GM vertex."""

    id: str
    x: float
    y: float
    role: MazeVertexRole
    neighbors: list[str]

    @classmethod
    def from_entity(cls, vertex: VertexGM) -> "VertexGMResponse":
        """Build the response from a core vertex.

        Receives:
            vertex: VertexGM to represent.
        Returns:
            VertexGMResponse: serializable representation, with neighbors
            given by identifier.
        """
        return cls(
            id=vertex.get_id(),
            x=vertex.get_x(),
            y=vertex.get_y(),
            role=vertex.get_role(),
            neighbors=[neighbor.get_id() for neighbor in vertex.get_neighbors()],
        )
