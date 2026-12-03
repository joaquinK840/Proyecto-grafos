from dataclasses import dataclass

if __package__.startswith("backend."):
    from ...utils.number_validator import validate_positive, validate_positive_int
else:
    from utils.number_validator import validate_positive, validate_positive_int


@dataclass(frozen=True)
class HelicopterSettings:
    """Scenario rules for purchasing and operating helicopters."""

    max_count: int = 1
    speed: float = 10.0
    purchase_cost: int = 100
    flight_cost: int = 100
    max_uses: int = 3

    def __post_init__(self):
        validate_positive_int(self.max_count, "helicopter_count")
        validate_positive(self.speed, "helicopter_speed")
        validate_positive_int(self.max_uses, "helicopter_max_uses")
        for field_name, amount in (
            ("helicopter_purchase_cost", self.purchase_cost),
            ("helicopter_cost", self.flight_cost),
        ):
            if isinstance(amount, bool) or not isinstance(amount, int):
                raise TypeError(f"{field_name} must be an integer")
            if amount < 0:
                raise ValueError(f"{field_name} cannot be negative")
