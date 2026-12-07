if __package__.startswith("backend."):
    from ...utils.number_validator import validate_positive
else:
    from utils.number_validator import validate_positive


class CombatSchedule:
    """Times of the combat updates of the logical clock.

    The k-th update happens at k · interval. Computing it from the index,
    instead of adding the interval again and again, keeps 0.1 s steps free
    of floating point drift (checked after 1000 steps).
    """

    def __init__(self, interval: float):
        """Create the schedule before the first update.

        Receives:
            interval: seconds between two updates (> 0).
        Returns:
            None.
        Raises:
            TypeError / ValueError: if the interval is not positive.
        """
        self._interval = validate_positive(interval, "combat_interval")
        self._index = 0

    def get_interval(self) -> float:
        """Return the seconds between two updates.

        Receives: nothing.
        Returns:
            float: interval.
        """
        return self._interval

    def next_time(self) -> float:
        """Return the time of the next update and move to it.

        Receives: nothing.
        Returns:
            float: k · interval for the next k.
        """
        self._index += 1
        return self._index * self._interval
