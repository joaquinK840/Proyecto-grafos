from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.helicoptero.helicopter_settings import HelicopterSettings
else:
    from core.helicoptero.helicopter_settings import HelicopterSettings


class HelicopterSettingsResponse(BaseModel):
    """API representation of the configured helicopter fleet and costs (point 9).

    Attributes:
        max_count: maximum helicopters that can be bought.
        speed: flight speed in map units per second.
        purchase_cost: price of one helicopter.
        flight_cost: price charged per flight operation.
        max_uses: flight operations a helicopter can make.
    """

    max_count: int
    speed: float
    purchase_cost: int
    flight_cost: int
    max_uses: int

    @classmethod
    def from_entity(cls, settings: HelicopterSettings) -> "HelicopterSettingsResponse":
        """Build the response from the core settings.

        Receives:
            settings: HelicopterSettings of the scenario.
        Returns:
            HelicopterSettingsResponse: limit of helicopters, speed, purchase
            and flight costs and maximum uses, copied field by field.
        """
        return cls(
            max_count=settings.max_count,
            speed=settings.speed,
            purchase_cost=settings.purchase_cost,
            flight_cost=settings.flight_cost,
            max_uses=settings.max_uses,
        )
