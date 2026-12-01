if __package__.startswith("backend."):
    from ..utils.number_validator import validate_finite
else:
    from utils.number_validator import validate_finite


class LogicalClock:
    """Deterministic simulation time advanced explicitly in seconds."""

    def __init__(self):
        self._seconds = 0.0

    def get_seconds(self) -> float:
        """Return elapsed logical time in seconds."""
        return self._seconds

    def advance(self, elapsed_seconds: float) -> float:
        """Advance by a finite, non-negative duration and return the new time."""
        elapsed = validate_finite(elapsed_seconds, "elapsed_seconds")
        if elapsed < 0:
            raise ValueError("elapsed_seconds cannot be negative")
        new_time = validate_finite(self._seconds + elapsed, "current_time")
        self._seconds = new_time
        return self._seconds
