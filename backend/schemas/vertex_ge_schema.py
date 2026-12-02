from typing import Optional

from pydantic import BaseModel, ConfigDict

if __package__.startswith("backend."):
    from ..core.vertice.GE.position_type import PositionType
    from ..core.vertice.GE.vertexGE import VertexGE
else:
    from core.vertice.GE.position_type import PositionType
    from core.vertice.GE.vertexGE import VertexGE


class VertexGEInput(BaseModel):
    """Shape of a GE vertex inside the scenario JSON.

    Only checks types; the domain rules (positive coordinates, non-empty
    id, tower data only on tower candidates...) are enforced by
    ``VertexGE`` when the graph is built.

    Attributes:
        surveillance_radius: R_V, required for tower candidates.
        height: tower height z, optional for tower candidates (default 0).
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    x: float
    y: float
    position_type: PositionType
    surveillance_radius: Optional[float] = None
    height: Optional[float] = None


class VertexGEResponse(BaseModel):
    """API representation of a GE vertex."""

    id: str
    x: float
    y: float
    position_type: PositionType
    surveillance_radius: Optional[float]
    height: Optional[float]
    neighbors: list[str]

    @classmethod
    def from_entity(cls, vertex: VertexGE) -> "VertexGEResponse":
        """Build the response from a core vertex.

        Receives:
            vertex: VertexGE to represent.
        Returns:
            VertexGEResponse: serializable representation, with neighbors
            given by identifier and the tower data (None when the position
            is not a tower candidate).
        """
        return cls(
            id=vertex.get_id(),
            x=vertex.get_x(),
            y=vertex.get_y(),
            position_type=vertex.get_position_type(),
            surveillance_radius=vertex.get_surveillance_radius(),
            height=vertex.get_height(),
            neighbors=[neighbor.get_id() for neighbor in vertex.get_neighbors()],
        )
