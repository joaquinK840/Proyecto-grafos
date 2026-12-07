from typing import Optional

from pydantic import BaseModel, ConfigDict

if __package__.startswith("backend."):
    from ..core.arista.GE.connection_type import ConnectionType
else:
    from core.arista.GE.connection_type import ConnectionType


class EdgeGEInput(BaseModel):
    """Shape of a GE edge inside the scenario JSON.

    ``v1`` / ``v2`` are vertex identifiers. Only checks types; positive
    times, bridge resistances and "at least one transport mode" are
    enforced by ``EdgeGE`` when the graph is built.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    v1: str
    v2: str
    connection_type: ConnectionType
    foot_time: Optional[float] = None
    moto_time: Optional[float] = None
    max_resistance: Optional[int] = None
    current_resistance: Optional[int] = None
    enabled: bool = True
