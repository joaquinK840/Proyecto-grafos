from pydantic import BaseModel, ConfigDict

if __package__.startswith("backend."):
    from ..core.tropa.soldier_type import SoldierType
else:
    from core.tropa.soldier_type import SoldierType


class PlaceSoldierRequest(BaseModel):
    """Body to place a soldier in a tower before starting (provisional, free).

    Attributes:
        tower_id: built tower that receives it.
        soldier_type: infantry, sniper or artillery.
    """

    model_config = ConfigDict(extra="forbid")

    tower_id: str
    soldier_type: SoldierType
