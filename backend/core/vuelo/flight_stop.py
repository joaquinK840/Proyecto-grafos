from dataclasses import dataclass
from enum import Enum

if __package__.startswith("backend."):
    from ..vertice.GE.vertexGE import VertexGE
else:
    from core.vertice.GE.vertexGE import VertexGE


class FlightStopKind(Enum):
    """What the helicopter does at a stop.

    Values:
        PICKUP: collects the passengers.
        TOWER: unloads the soldiers assigned to that tower.
        BASE: ends the operation; leaves the soldiers without a place.
    """

    PICKUP = "pickup"
    TOWER = "tower"
    BASE = "base"


@dataclass(frozen=True)
class FlightStop:
    """One stop of a flight itinerary, decided when the flight is authorized.

    Attributes:
        kind: FlightStopKind.
        vertex: GE vertex of the stop.
        soldier_ids: passengers involved at this stop (collected, unloaded
            or returned to the base).
    """

    kind: FlightStopKind
    vertex: VertexGE
    soldier_ids: tuple = ()
