from pydantic import BaseModel, ConfigDict

if __package__.startswith("backend."):
    from ..core.vertice.GM.maze_vertex_role import MazeVertexRole
else:
    from core.vertice.GM.maze_vertex_role import MazeVertexRole


class VertexGMInput(BaseModel):
    """Shape of a GM vertex inside the scenario JSON.

    Only checks types; the domain rules are enforced by ``VertexGM``.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    x: float
    y: float
    role: MazeVertexRole = MazeVertexRole.NORMAL
