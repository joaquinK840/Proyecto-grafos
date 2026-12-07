from typing import Optional

if __package__.startswith("backend."):
    from .helicopter_settings import HelicopterSettings
    from .helicopter_status import HelicopterStatus
    from ..movimiento.leg import Leg
    from ..vertice.GE.vertexGE import VertexGE
    from ...utils.number_validator import validate_identifier
else:
    from core.helicoptero.helicopter_settings import HelicopterSettings
    from core.helicoptero.helicopter_status import HelicopterStatus
    from core.movimiento.leg import Leg
    from core.vertice.GE.vertexGE import VertexGE
    from utils.number_validator import validate_identifier


class Helicopter:
    """An aircraft of the resistance (point 9).

    It keeps only its own state: where it is, the leg it is flying, how many
    operations it has left and the operation it is serving. Speed, flight
    cost and use limit come from the scenario ``HelicopterSettings``, which
    are validated once when they are created, so they are not checked again
    here.
    """

    def __init__(self, helicopter_id: str, position: VertexGE, settings: HelicopterSettings):
        """Create an idle helicopter with every use available.

        Receives:
            helicopter_id: unique identifier (``helicopter-01``).
            position: GE vertex where it is (the base when bought).
            settings: HelicopterSettings of the scenario.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if the identifier is invalid.
        """
        self._id = validate_identifier(helicopter_id, "helicopter_id")
        self._position = position
        self._settings = settings
        self._uses_remaining = settings.max_uses
        self._flight_id: Optional[str] = None
        self._leg: Optional[Leg] = None

    def get_id(self) -> str:
        """Return the helicopter identifier.

        Receives: nothing.
        Returns:
            str: identifier.
        """
        return self._id

    def get_position(self) -> VertexGE:
        """Return the last vertex reached (the one it left while flying).

        Receives: nothing.
        Returns:
            VertexGE: current or last vertex.
        """
        return self._position

    def get_speed(self) -> float:
        """Return the constant flight speed.

        Receives: nothing.
        Returns:
            float: plane units per second.
        """
        return self._settings.speed

    def get_flight_cost(self) -> int:
        """Return the fixed price of one operation.

        Receives: nothing.
        Returns:
            int: cost charged per flight (point 9 "costo fijo").
        """
        return self._settings.flight_cost

    def get_max_uses(self) -> int:
        """Return how many operations an aircraft can do.

        Receives: nothing.
        Returns:
            int: use limit of the scenario.
        """
        return self._settings.max_uses

    def get_uses_remaining(self) -> int:
        """Return how many operations it still can do.

        Receives: nothing.
        Returns:
            int: uses left.
        """
        return self._uses_remaining

    def get_flight_id(self) -> Optional[str]:
        """Return the operation it is serving.

        Receives: nothing.
        Returns:
            Optional[str]: flight id, or None when idle.
        """
        return self._flight_id

    def get_leg(self) -> Optional[Leg]:
        """Return the leg being flown.

        Receives: nothing.
        Returns:
            Optional[Leg]: current leg, or None when standing.
        """
        return self._leg

    def get_status(self) -> HelicopterStatus:
        """Return whether it can take a new operation.

        Receives: nothing.
        Returns:
            HelicopterStatus: IN_FLIGHT while serving an operation,
            EXHAUSTED without uses left, AVAILABLE otherwise.
        """
        if self._flight_id is not None:
            return HelicopterStatus.IN_FLIGHT
        if self._uses_remaining == 0:
            return HelicopterStatus.EXHAUSTED
        return HelicopterStatus.AVAILABLE

    def position(self, now: float) -> tuple:
        """Return where the aircraft is.

        Receives:
            now: time to evaluate.
        Returns:
            tuple[float, float]: its vertex, or the point of its current leg.
        """
        if self._leg is None:
            return self._position.get_coordinates()
        return self._leg.position(now)

    def dispatch(self, flight_id: str) -> None:
        """Assign an operation; it consumes ONE use for all its legs.

        Receives:
            flight_id: operation it will serve.
        Returns:
            None.
        Raises:
            ValueError: if it is not available.
        """
        if self.get_status() is not HelicopterStatus.AVAILABLE:
            raise ValueError(f"helicopter {self._id} is not available")
        self._flight_id = validate_identifier(flight_id, "flight_id")
        self._uses_remaining -= 1

    def start_leg(self, target: VertexGE, departure: float, duration: float) -> Leg:
        """Fly in a straight line from its position to a vertex.

        Receives:
            target: GE vertex to reach.
            departure: start time.
            duration: seconds of the leg (distance / speed).
        Returns:
            Leg: the new leg.
        Raises:
            ValueError: if it has no operation or is already flying a leg.
        """
        if self._flight_id is None:
            raise ValueError(f"helicopter {self._id} has no active flight")
        if self._leg is not None:
            raise ValueError(f"helicopter {self._id} is already flying a leg")
        self._leg = Leg.starting(self._position, target, departure, duration)
        return self._leg

    def arrive(self) -> None:
        """Complete the current leg: the target becomes its position.

        Receives: nothing.
        Returns:
            None.
        Raises:
            ValueError: if it is not flying a leg.
        """
        if self._leg is None:
            raise ValueError(f"helicopter {self._id} is not flying a leg")
        self._position = self._leg.target
        self._leg = None

    def finish_flight(self, base: VertexGE) -> None:
        """Close the operation with the aircraft at the base.

        Receives:
            base: GE base.
        Returns:
            None.
        Raises:
            ValueError: if it had no operation.
        """
        if self._flight_id is None:
            raise ValueError(f"helicopter {self._id} has no active flight")
        self._position = base
        self._leg = None
        self._flight_id = None
