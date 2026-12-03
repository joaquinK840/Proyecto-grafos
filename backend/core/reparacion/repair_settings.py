from dataclasses import dataclass

if __package__.startswith("backend."):
    from ...utils.number_validator import validate_non_negative, validate_positive_int
else:
    from utils.number_validator import validate_non_negative, validate_positive_int


@dataclass(frozen=True)
class RepairSettings:
    """Scenario values that rule bridge reconstruction (points 3 and 8).

    Attributes:
        rebuild_time: seconds of work once the crew is at the bridge
            (``bridge_rebuild_time``, >= 0).
        crew_size: N engineers each repair needs (``bridge_rebuild_people``,
            > 0).
        engineer_cost: price of one engineer (``engineer_cost``, integer >= 0).
    """

    rebuild_time: float = 10.0
    crew_size: int = 2
    engineer_cost: int = 100

    def __post_init__(self):
        """Validate the values once, when the settings are created.

        Receives: nothing.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if a value is out of its domain.
        """
        validate_non_negative(self.rebuild_time, "rebuild_time")
        validate_positive_int(self.crew_size, "crew_size")
        if isinstance(self.engineer_cost, bool) or not isinstance(self.engineer_cost, int):
            raise TypeError("engineer_cost must be an integer")
        if self.engineer_cost < 0:
            raise ValueError("engineer_cost cannot be negative")
