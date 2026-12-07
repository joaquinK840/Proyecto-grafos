from dataclasses import dataclass
from typing import Optional

if __package__.startswith("backend."):
    from ...utils.geometry import point_along_segment
    from ...utils.number_validator import validate_non_negative
    from ...utils.tolerances import TIME_TOLERANCE
else:
    from utils.geometry import point_along_segment
    from utils.number_validator import validate_non_negative
    from utils.tolerances import TIME_TOLERANCE


@dataclass(frozen=True)
class Leg:
    """One straight move between two vertices on the logical clock.

    Every moving thing of the confrontation crosses its way one leg at a
    time: the convoy (a GM corridor), a ground trip (a GE edge) and a
    helicopter (a straight flight between two GE positions). They all share
    this value object, so the timing data and the position on the plane are
    computed in a single place.

    Attributes:
        origin: vertex the leg starts at (it has ``get_coordinates``).
        target: vertex the leg ends at.
        departure: logical time the leg starts (>= 0).
        arrival: logical time the leg ends (>= departure).
        via: edge or corridor being crossed; None for a flight.
    """

    origin: object
    target: object
    departure: float
    arrival: float
    via: Optional[object] = None

    def __post_init__(self):
        """Validate the times once, when the leg is created.

        Receives: nothing.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if a time is invalid or the arrival is
            before the departure.
        """
        validate_non_negative(self.departure, "departure")
        validate_non_negative(self.arrival, "arrival")
        if self.arrival < self.departure:
            raise ValueError("a leg cannot arrive before it departs")

    @classmethod
    def starting(cls, origin, target, departure: float, duration: float, via=None) -> "Leg":
        """Create a leg from its departure and its duration.

        Receives:
            origin: vertex where it starts.
            target: vertex where it ends.
            departure: start time (>= 0).
            duration: seconds it takes (>= 0).
            via: crossed edge or corridor, if any.
        Returns:
            Leg: the move, with arrival = departure + duration.
        Raises:
            TypeError / ValueError: if a value is invalid.
        """
        start = validate_non_negative(departure, "departure")
        return cls(origin, target, start, start + validate_non_negative(duration, "duration"), via)

    def duration(self) -> float:
        """Return how long the leg takes.

        Receives: nothing.
        Returns:
            float: arrival - departure.
        """
        return self.arrival - self.departure

    def has_arrived(self, now: float) -> bool:
        """Tell whether the leg is over at a given time.

        Receives:
            now: time to check.
        Returns:
            bool: True if ``now`` reached the arrival (with the clock
            tolerance, so equal instants computed differently still match).
        """
        return now >= self.arrival - TIME_TOLERANCE

    def position(self, now: float) -> tuple:
        """Return where the mover is at a given time.

        Receives:
            now: time to evaluate.
        Returns:
            tuple[float, float]: a point of the segment origin-target.
        How it works:
            Constant speed, so it reuses ``utils.geometry.point_along_segment``
            with the covered fraction; an instantaneous leg (duration 0) is
            already at its target.
        """
        if self.duration() == 0:
            return self.target.get_coordinates()
        return point_along_segment(
            self.origin.get_coordinates(), self.target.get_coordinates(),
            self.departure, self.duration(), now,
        )
