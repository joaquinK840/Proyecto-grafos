from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.vertice.GE.position_type import PositionType
    from ..core.vertice.GE.vertexGE import VertexGE
else:
    from core.vertice.GE.position_type import PositionType
    from core.vertice.GE.vertexGE import VertexGE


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
