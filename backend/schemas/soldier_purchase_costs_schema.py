from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.tropa.soldier_purchase_costs import SoldierPurchaseCosts
else:
    from core.tropa.soldier_purchase_costs import SoldierPurchaseCosts


class SoldierPurchaseCostsResponse(BaseModel):
    """API representation of the scenario's soldier purchase prices."""

    infantry: int
    sniper: int
    artillery: int

    @classmethod
    def from_entity(cls, costs: SoldierPurchaseCosts) -> "SoldierPurchaseCostsResponse":
        return cls(
            infantry=costs.infantry,
            sniper=costs.sniper,
            artillery=costs.artillery,
        )
