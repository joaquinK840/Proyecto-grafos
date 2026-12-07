from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.helicoptero.helicopter import Helicopter
else:
    from core.helicoptero.helicopter import Helicopter


class HelicopterStateResponse(BaseModel):
    """API representation of an aircraft of the fleet (point 9).

    Attributes:
        id: helicopter id.
        status: available, in_flight or exhausted.
        speed: constant flight speed.
        cost: fixed price of each operation.
        uses_remaining / max_uses: operations left and allowed.
        current_vertex_id: vertex where it is (or the one it left).
        target_vertex_id: vertex it flies to (None when standing).
        flight_id: operation it serves (None when idle).
        x, y: position now.
    """

    id: str
    status: str
    speed: float
    cost: int
    uses_remaining: int
    max_uses: int
    current_vertex_id: str
    target_vertex_id: Optional[str]
    flight_id: Optional[str]
    x: float
    y: float

    @classmethod
    def from_entity(cls, helicopter: Helicopter, now: float) -> "HelicopterStateResponse":
        """Build the response from a core helicopter.

        Receives:
            helicopter: Helicopter.
            now: current logical time (for the position).
        Returns:
            HelicopterStateResponse: serializable representation.
        """
        x, y = helicopter.position(now)
        leg = helicopter.get_leg()
        return cls(
            id=helicopter.get_id(),
            status=helicopter.get_status().value,
            speed=helicopter.get_speed(),
            cost=helicopter.get_flight_cost(),
            uses_remaining=helicopter.get_uses_remaining(),
            max_uses=helicopter.get_max_uses(),
            current_vertex_id=helicopter.get_position().get_id(),
            target_vertex_id=None if leg is None else leg.target.get_id(),
            flight_id=helicopter.get_flight_id(),
            x=x,
            y=y,
        )
