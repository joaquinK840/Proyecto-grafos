from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.helicoptero.helicopter_settings import HelicopterSettings
else:
    from core.helicoptero.helicopter_settings import HelicopterSettings


class HelicopterSettingsResponse(BaseModel):
    """API representation of the configured helicopter fleet and costs."""

    max_count: int
    speed: float
    purchase_cost: int
    flight_cost: int
    max_uses: int

    @classmethod
    def from_entity(cls, settings: HelicopterSettings) -> "HelicopterSettingsResponse":
        return cls(
            max_count=settings.max_count,
            speed=settings.speed,
            purchase_cost=settings.purchase_cost,
            flight_cost=settings.flight_cost,
            max_uses=settings.max_uses,
        )
