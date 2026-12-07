from dataclasses import dataclass

if __package__.startswith("backend."):
    from ...utils.number_validator import (
        validate_non_negative_int, validate_positive, validate_positive_int,
    )
else:
    from utils.number_validator import (
        validate_non_negative_int, validate_positive, validate_positive_int,
    )


@dataclass(frozen=True)
class HelicopterSettings:
    """Scenario rules of the helicopter fleet (point 9).

    The values come from the scenario JSON; their defaults live only in
    ``parameters_schema``. They are validated once here, so a
    ``Helicopter`` trusts them.

    Attributes:
        max_count: helicopters that can be bought (``helicopter_count``, > 0).
        speed: constant flight speed (``helicopter_speed``, > 0).
        purchase_cost: price to buy one (``helicopter_purchase_cost``, >= 0).
        flight_cost: fixed price of each operation (``helicopter_cost``, >= 0).
        max_uses: operations per aircraft (``helicopter_max_uses``, > 0).
    """

    max_count: int
    speed: float
    purchase_cost: int
    flight_cost: int
    max_uses: int

    def __post_init__(self):
        """Validate the rules once, when they are created.

        Receives: nothing.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if a value is out of its domain.
        """
        validate_positive_int(self.max_count, "helicopter_count")
        validate_positive(self.speed, "helicopter_speed")
        validate_positive_int(self.max_uses, "helicopter_max_uses")
        validate_non_negative_int(self.purchase_cost, "helicopter_purchase_cost")
        validate_non_negative_int(self.flight_cost, "helicopter_cost")
