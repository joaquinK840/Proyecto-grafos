from dataclasses import dataclass

if __package__.startswith("backend."):
    from ..vertice.GE.vertexGE import VertexGE
else:
    from core.vertice.GE.vertexGE import VertexGE
from enum import Enum


class FlightStopKind(Enum):
    PICKUP = "pickup"
    TOWER = "tower"
    BASE = "base"


@dataclass(frozen=True)
class FlightStop:
    """One pickup, distribution or return stop in a flight plan."""

    kind: FlightStopKind
    vertex: VertexGE
    soldier_ids: tuple[str, ...] = ()
