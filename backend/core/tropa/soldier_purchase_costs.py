from dataclasses import dataclass

if __package__.startswith("backend."):
    from .soldier_type import SoldierType
else:
    from core.tropa.soldier_type import SoldierType


@dataclass(frozen=True)
class SoldierPurchaseCosts:
    """Scenario-configured purchase prices for soldier specialties."""

    infantry: int = 100
    sniper: int = 300
    artillery: int = 500

    def __post_init__(self):
        for field_name, amount in (
            ("infantry_cost", self.infantry),
            ("sniper_cost", self.sniper),
            ("artillery_cost", self.artillery),
        ):
            if isinstance(amount, bool) or not isinstance(amount, int):
                raise TypeError(f"{field_name} must be an integer")
            if amount < 0:
                raise ValueError(f"{field_name} cannot be negative")

    def for_type(self, soldier_type: SoldierType) -> int:
        """Return the configured purchase price for one specialty."""
        return {
            SoldierType.INFANTRY: self.infantry,
            SoldierType.SNIPER: self.sniper,
            SoldierType.ARTILLERY: self.artillery,
        }[soldier_type]
