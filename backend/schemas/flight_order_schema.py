from pydantic import BaseModel, ConfigDict


class FlightOrderRequest(BaseModel):
    """Request body for authorizing one helicopter operation."""

    model_config = ConfigDict(extra="forbid")

    helicopter_id: str
    origin_id: str
    destination_id: str
    soldier_ids: list[str]
