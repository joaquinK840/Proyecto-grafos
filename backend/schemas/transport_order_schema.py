from pydantic import BaseModel, ConfigDict, Field

if __package__.startswith("backend."):
    from ..core.arista.GE.travel_mode import TravelMode
else:
    from core.arista.GE.travel_mode import TravelMode


class TransportOrderRequest(BaseModel):
    """Body to order a ground transport of soldiers (point 7).

    Only the shape is checked here; the rules (soldiers per mode, route,
    capacity...) are checked by the core so they live in a single place.

    Attributes:
        origin_id: GE position where the soldiers are.
        destination_id: GE position where they go.
        mode: "foot" or "moto".
        soldier_ids: soldiers to move.
    """

    model_config = ConfigDict(extra="forbid")

    origin_id: str = Field(min_length=1)
    destination_id: str = Field(min_length=1)
    mode: TravelMode
    soldier_ids: list[str]
