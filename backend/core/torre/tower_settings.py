from dataclasses import dataclass

if __package__.startswith("backend."):
    from ...utils.number_validator import validate_non_negative_int, validate_positive_int
else:
    from utils.number_validator import validate_non_negative_int, validate_positive_int


@dataclass(frozen=True)
class TowerSettings:
    """Rules to build towers during a confrontation.

    The player chooses where to build (on GE tower candidates); the tower
    plan of point 4 is only a suggestion.

    Attributes:
        cost: price of one tower (>= 0, ``tower_cost`` of the JSON).
        limit: K, maximum towers built in a confrontation (> 0,
            ``tower_limit`` of the JSON).
    """

    cost: int
    limit: int

    def __post_init__(self):
        """Check both fields (receives nothing, returns None).

        Raises:
            TypeError / ValueError: if a field is not an integer in its range.
        """
        validate_non_negative_int(self.cost, "tower cost")
        validate_positive_int(self.limit, "tower limit")