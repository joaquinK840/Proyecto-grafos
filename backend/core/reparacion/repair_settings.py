from dataclasses import dataclass

if __package__.startswith("backend."):
    from ...utils.number_validator import validate_non_negative, validate_non_negative_int, validate_positive_int
else:
    from utils.number_validator import validate_non_negative, validate_non_negative_int, validate_positive_int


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

    rebuild_time: float
    crew_size: int
    engineer_cost: int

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
        validate_non_negative_int(self.engineer_cost, "engineer_cost")
