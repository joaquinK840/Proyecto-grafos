from typing import Optional

from pydantic import BaseModel, ConfigDict

if __package__.startswith("backend."):
    from ..core.vertice.GE.position_type import PositionType
else:
    from core.vertice.GE.position_type import PositionType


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
