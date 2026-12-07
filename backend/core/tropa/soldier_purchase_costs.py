from dataclasses import dataclass

if __package__.startswith("backend."):
    from .soldier_type import SoldierType
    from ...utils.number_validator import validate_enum, validate_non_negative_int
else:
    from core.tropa.soldier_type import SoldierType
    from utils.number_validator import validate_enum, validate_non_negative_int


@dataclass(frozen=True)
class SoldierPurchaseCosts:
    """Purchase price of each soldier specialty (point 10).

    The prices come from the scenario JSON (``infantry_cost``, ``sniper_cost``,
    ``artillery_cost``; their defaults live only in ``parameters_schema``),
    while the combat values of each specialty stay fixed in
    ``SOLDIER_CATALOG`` as the table of point 5 says.

    Attributes:
        infantry: price of an infantry soldier (integer >= 0).
        sniper: price of a sniper (integer >= 0).
        artillery: price of an artillery soldier (integer >= 0).
    """

    infantry: int
    sniper: int
    artillery: int

    def __post_init__(self):
        """Validate the prices once, when they are created.

        Receives: nothing.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if a price is not an integer >= 0.
        """
        validate_non_negative_int(self.infantry, "infantry_cost")
        validate_non_negative_int(self.sniper, "sniper_cost")
        validate_non_negative_int(self.artillery, "artillery_cost")

    def for_type(self, soldier_type: SoldierType) -> int:
        """Return the price of one specialty.

        Receives:
            soldier_type: specialty to buy.
        Returns:
            int: its price.
        Raises:
            TypeError: if the type is not a SoldierType.
        """
        validate_enum(soldier_type, SoldierType, "soldier_type")
        return {
            SoldierType.INFANTRY: self.infantry,
            SoldierType.SNIPER: self.sniper,
            SoldierType.ARTILLERY: self.artillery,
        }[soldier_type]
