from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.helicoptero.helicopter import Helicopter
else:
    from core.helicoptero.helicopter import Helicopter


class HelicopterStateResponse(BaseModel):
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
        x, y = helicopter.position(now)
        target = helicopter.get_target()
        return cls(
            id=helicopter.get_id(),
            status=helicopter.get_status().value,
            speed=helicopter.get_speed(),
            cost=helicopter.get_cost(),
            uses_remaining=helicopter.get_uses_remaining(),
            max_uses=helicopter.get_max_uses(),
            current_vertex_id=helicopter.get_position().get_id(),
            target_vertex_id=None if target is None else target.get_id(),
            flight_id=helicopter.get_flight_id(),
            x=x,
            y=y,
        )
