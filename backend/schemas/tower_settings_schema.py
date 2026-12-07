from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.torre.tower_settings import TowerSettings
else:
    from core.torre.tower_settings import TowerSettings


class TowerSettingsResponse(BaseModel):
    """API representation of the rules to build towers.

    Attributes:
        cost: price of one tower.
        limit: K, maximum towers in the confrontation.
    """

    cost: int
    limit: int

    @classmethod
    def from_entity(cls, settings: TowerSettings) -> "TowerSettingsResponse":
        """Build the response from the core settings.

        Receives:
            settings: TowerSettings of the confrontation.
        Returns:
            TowerSettingsResponse: cost and limit, copied.
        """
        return cls(cost=settings.cost, limit=settings.limit)