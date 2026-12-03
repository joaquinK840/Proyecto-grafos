from typing import Optional

if __package__.startswith("backend."):
    from .helicopter_status import HelicopterStatus
    from ..vertice.GE.vertexGE import VertexGE
    from ...utils.geometry import point_along_segment
    from ...utils.number_validator import validate_identifier, validate_positive, validate_positive_int
else:
    from core.helicoptero.helicopter_status import HelicopterStatus
    from core.vertice.GE.vertexGE import VertexGE
    from utils.geometry import point_along_segment
    from utils.number_validator import validate_identifier, validate_positive, validate_positive_int


class Helicopter:
    """A configurable aircraft assigned to one simulation."""

    def __init__(self, helicopter_id: str, position: VertexGE, speed: float,
                 cost: int, max_uses: int):
        self._id = validate_identifier(helicopter_id, "helicopter_id")
        self._position = position
        self._speed = validate_positive(speed, "helicopter_speed")
        if isinstance(cost, bool) or not isinstance(cost, int):
            raise TypeError("helicopter_cost must be an integer")
        if cost < 0:
            raise ValueError("helicopter_cost cannot be negative")
        self._cost = cost
        self._max_uses = validate_positive_int(max_uses, "helicopter_max_uses")
        self._uses_remaining = self._max_uses
        self._flight_id: Optional[str] = None
        self._target = None
        self._departure: Optional[float] = None
        self._arrival: Optional[float] = None
        self._start_coordinates = position.get_coordinates()

    def get_id(self) -> str:
        return self._id

    def get_position(self) -> VertexGE:
        return self._position

    def get_speed(self) -> float:
        return self._speed

    def get_cost(self) -> int:
        return self._cost

    def get_max_uses(self) -> int:
        return self._max_uses

    def get_uses_remaining(self) -> int:
        return self._uses_remaining

    def get_flight_id(self) -> Optional[str]:
        return self._flight_id

    def get_target(self):
        return self._target

    def get_arrival_time(self) -> Optional[float]:
        return self._arrival

    def get_status(self) -> HelicopterStatus:
        if self._flight_id is not None:
            return HelicopterStatus.IN_FLIGHT
        if self._uses_remaining == 0:
            return HelicopterStatus.EXHAUSTED
        return HelicopterStatus.AVAILABLE

    def position(self, now: float) -> tuple[float, float]:
        if self._target is None or self._arrival is None or self._departure is None:
            return self._position.get_coordinates()
        duration = self._arrival - self._departure
        if duration == 0:
            return self._target.get_coordinates()
        return point_along_segment(
            self._start_coordinates, self._target.get_coordinates(),
            self._departure, duration, now,
        )

    def dispatch(self, flight_id: str) -> None:
        if self.get_status() is not HelicopterStatus.AVAILABLE:
            raise ValueError(f"helicopter {self._id} is not available")
        self._flight_id = validate_identifier(flight_id, "flight_id")
        self._uses_remaining -= 1

    def start_leg(self, target: VertexGE, departure: float, arrival: float) -> None:
        if self._flight_id is None:
            raise ValueError(f"helicopter {self._id} has no active flight")
        if arrival < departure:
            raise ValueError("arrival cannot be before departure")
        self._start_coordinates = self._position.get_coordinates()
        self._target = target
        self._departure = departure
        self._arrival = arrival

    def arrive(self) -> None:
        if self._flight_id is None or self._target is None:
            raise ValueError(f"helicopter {self._id} is not flying a leg")
        self._position = self._target
        self._target = None
        self._departure = None
        self._arrival = None
        self._start_coordinates = self._position.get_coordinates()

    def finish_flight(self, base) -> None:
        if self._flight_id is None:
            raise ValueError(f"helicopter {self._id} has no active flight")
        self._position = base
        self._target = None
        self._departure = None
        self._arrival = None
        self._start_coordinates = base.get_coordinates()
        self._flight_id = None
