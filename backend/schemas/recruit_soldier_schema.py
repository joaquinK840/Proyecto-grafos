from pydantic import BaseModel, ConfigDict

if __package__.startswith("backend."):
    from ..core.tropa.soldier_type import SoldierType
else:
    from core.tropa.soldier_type import SoldierType


class RecruitSoldierRequest(BaseModel):
    """Body to buy a soldier (it appears at the base).

    Attributes:
        soldier_type: "infantry", "sniper" or "artillery".
    """

    model_config = ConfigDict(extra="forbid")

    soldier_type: SoldierType
