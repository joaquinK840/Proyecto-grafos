from typing import Optional

if __package__.startswith("backend."):
    from .convoy_status import ConvoyStatus
    from .funciones.interpolate_position import interpolate_position
    from ...utils.number_validator import validate_non_negative
    from ...utils.tolerances import TIME_TOLERANCE
else:
    from core.convoy.convoy_status import ConvoyStatus
    from core.convoy.funciones.interpolate_position import interpolate_position
    from utils.number_validator import validate_non_negative
    from utils.tolerances import TIME_TOLERANCE


class Convoy:
    """The enemy formation moving through the maze GM (point 6).

    Every machine keeps its own identity and resistance (``EnemyUnit``), but
    all living machines share ONE position and ONE route as a compact
    formation: there are no collisions nor overtaking. The formation is
    either stopped at an intersection or crossing a corridor, and once it
    enters a corridor it cannot change direction until the other end.
    """

    def __init__(self, units: list, start_vertex):
        """Create the formation at its starting intersection (the GM entry).

        Receives:
            units: EnemyUnit list (for example from ``build_convoy_units``).
            start_vertex: VertexGM where it starts.
        Returns:
            None.
        Raises:
            ValueError: if there are no units.
        """
        if not units:
            raise ValueError("the convoy must have at least one machine")
        self._units = sorted(units, key=lambda unit: unit.get_id())
        self._status = ConvoyStatus.AT_VERTEX
        self._current = start_vertex
        self._previous = None
        self._visited = [start_vertex]
        self._corridor = None
        self._target = None
        self._departure: Optional[float] = None
        self._arrival: Optional[float] = None

    def get_units(self) -> list:
        """Return every machine, alive or not.

        Receives: nothing.
        Returns:
            list[EnemyUnit]: ordered by id.
        """
        return list(self._units)

    def get_alive_units(self) -> list:
        """Return the machines still operative.

        Receives: nothing.
        Returns:
            list[EnemyUnit]: living machines, ordered by id.
        """
        return [unit for unit in self._units if unit.is_alive()]

    def is_destroyed(self) -> bool:
        """Tell whether every machine has been destroyed.

        Receives: nothing.
        Returns:
            bool: True when no machine is alive (victory by elimination).
        """
        return not self.get_alive_units()

    def get_status(self) -> ConvoyStatus:
        """Return whether it is at an intersection or inside a corridor.

        Receives: nothing.
        Returns:
            ConvoyStatus: current state.
        """
        return self._status

    def get_current_vertex(self):
        """Return the last intersection reached.

        Receives: nothing.
        Returns:
            VertexGM: where it is (AT_VERTEX) or the vertex it left (IN_CORRIDOR).
        """
        return self._current

    def get_previous_vertex(self):
        """Return the intersection visited immediately before the current one.

        Receives: nothing.
        Returns:
            Optional[VertexGM]: None at the start. Used by the navigation to
            avoid going straight back.
        """
        return self._previous

    def get_corridor(self):
        """Return the corridor being crossed.

        Receives: nothing.
        Returns:
            Optional[EdgeGM]: the corridor, or None when at an intersection.
        """
        return self._corridor

    def get_arrival_time(self) -> Optional[float]:
        """Return when it reaches the end of the current corridor.

        Receives: nothing.
        Returns:
            Optional[float]: arrival time, or None when at an intersection.
        """
        return self._arrival

    def get_visited(self) -> list:
        """Return the intersections visited, in order.

        Receives: nothing.
        Returns:
            list[VertexGM]: route travelled so far (with repetitions if it
            ever went back).
        """
        return list(self._visited)

    def start_corridor(self, edge, now: float) -> None:
        """Enter a corridor from the current intersection.

        Receives:
            edge: EdgeGM that touches the current vertex.
            now: departure time.
        Returns:
            None.
        How it works:
            Stores the corridor, the target vertex (the other end) and the
            arrival time now + t(e).
        Raises:
            ValueError: if it is already in a corridor, the corridor does not
            touch the current vertex or it is not available.
        """
        departure = validate_non_negative(now, "now")
        if self._status is ConvoyStatus.IN_CORRIDOR:
            raise ValueError("the convoy cannot change corridor before reaching an intersection")
        if not edge.connects(self._current):
            raise ValueError(f"corridor {edge.get_id()} does not leave {self._current.get_id()}")
        if not edge.is_available():
            raise ValueError(f"corridor {edge.get_id()} is not available")
        self._status = ConvoyStatus.IN_CORRIDOR
        self._corridor = edge
        self._target = edge.get_opposite(self._current)
        self._departure = departure
        self._arrival = departure + edge.get_travel_time()

    def update(self, now: float) -> bool:
        """Advance the clock; reach the end of the corridor if it is time.

        Receives:
            now: current time.
        Returns:
            bool: True if it has just arrived at an intersection.
        How it works:
            When ``now`` reaches the arrival time, the vertex it left becomes
            the previous one, the corridor end becomes the current one and
            the formation stops (AT_VERTEX) waiting for the next decision.
        """
        if self._status is not ConvoyStatus.IN_CORRIDOR:
            return False
        if now < self._arrival - TIME_TOLERANCE:
            return False
        self._previous, self._current = self._current, self._target
        self._visited.append(self._current)
        self._status = ConvoyStatus.AT_VERTEX
        self._corridor = self._target = None
        self._departure = self._arrival = None
        return True

    def position(self, now: float) -> tuple:
        """Return the shared position of the formation.

        Receives:
            now: time to evaluate.
        Returns:
            tuple[float, float]: (x, y) of the current intersection, or the
            interpolated point inside the corridor. It is the
            ``target_position`` the combat uses.
        """
        if self._status is ConvoyStatus.AT_VERTEX:
            return self._current.get_coordinates()
        return interpolate_position(
            self._current.get_coordinates(),
            self._target.get_coordinates(),
            self._departure,
            self._arrival - self._departure,
            now,
        )
