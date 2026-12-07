from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.tropa.soldier_purchase_costs import SoldierPurchaseCosts
else:
    from core.tropa.soldier_purchase_costs import SoldierPurchaseCosts


class SoldierPurchaseCostsResponse(BaseModel):
    """API representation of the scenario's soldier purchase prices (point 7).

    Attributes:
        infantry / sniper / artillery: price of one soldier of that type.
    """

    infantry: int
    sniper: int
    artillery: int

    @classmethod
    def from_entity(cls, costs: SoldierPurchaseCosts) -> "SoldierPurchaseCostsResponse":
        """Build the response from the core costs.

        Receives:
            costs: SoldierPurchaseCosts of the scenario.
        Returns:
            SoldierPurchaseCostsResponse: price of each specialty.
        """
        return cls(
            infantry=costs.infantry,
            sniper=costs.sniper,
            artillery=costs.artillery,
        )
