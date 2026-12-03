from typing import Optional

if __package__.startswith("backend."):
    from ..arista.GE.funciones.select_ge_weight import select_ge_weight
    from ..arista.GE.travel_mode import TravelMode
    from ..estructurasAux.queue.queue import queue
    from .trip_purpose import TripPurpose
    from .trip_status import TripStatus
    from ...utils.geometry import point_along_segment
    from ...utils.number_validator import validate_identifier, validate_non_negative
else:
    from core.arista.GE.funciones.select_ge_weight import select_ge_weight
    from core.arista.GE.travel_mode import TravelMode
    from core.estructurasAux.queue.queue import queue
    from core.traslado.trip_purpose import TripPurpose
    from core.traslado.trip_status import TripStatus
    from utils.geometry import point_along_segment
    from utils.number_validator import validate_identifier, validate_non_negative


class Trip:
    """One ground trip over GE: a soldier transport (point 7) or the walk of
    a repair crew to a destroyed bridge and back (point 8).

    The units of the trip move together (one soldier on foot, one or two on
    the same motorcycle, or a crew of engineers on foot). The trip keeps:
        - fixed data: id, purpose, mode, units, origin, destination and, for
          repair walks, the repair job id;
        - the vertex where it is (or the one it left, while on an edge);
        - the pending route as a FIFO ``queue`` of (edge, next vertex) legs,
          consumed one leg at a time, O(1) each;
        - the current leg: edge, target vertex, departure and arrival;
        - its TripStatus.
    It only stores state; deciding what to do at each vertex lives in
    ``funciones.continue_trip``.
    """

    def __init__(self, trip_id: str, mode: TravelMode, units: list, origin, destination, route,
                 purpose: TripPurpose = TripPurpose.TRANSPORT, job_id: Optional[str] = None):
        """Create a trip standing at its origin.

        Receives:
            trip_id: unique identifier (``trip-01``).
            mode: TravelMode of the trip.
            units: soldiers or engineers that travel.
            origin: VertexGE where it starts.
            destination: VertexGE where it ends.
            route: PathResult from the origin to the destination.
            purpose: TripPurpose (soldier transport by default).
            job_id: repair job of a crew walk (None for transports).
        Returns:
            None.
        How it works:
            Loads the legs of the route into the pending queue. The first
            leg starts with ``start_leg``.
        Raises:
            TypeError / ValueError: if the id, mode or purpose are invalid or
            the route does not start at the origin.
        """
        if not isinstance(mode, TravelMode):
            raise TypeError("mode must be a TravelMode")
        if not isinstance(purpose, TripPurpose):
            raise TypeError("purpose must be a TripPurpose")
        self._id = validate_identifier(trip_id, "trip_id")
        self._mode = mode
        self._purpose = purpose
        self._job_id = job_id
        self._time_of = select_ge_weight(mode)
        self._units = list(units)
        self._origin = origin
        self._destination = destination
        self._current = origin
        self._remaining = queue()
        self._edge = None
        self._target = None
        self._departure: Optional[float] = None
        self._arrival: Optional[float] = None
        self._status = TripStatus.MOVING
        self.replan(route)

    # ----- queries -----

    def get_id(self) -> str:
        """Return the trip identifier.

        Receives: nothing.
        Returns:
            str: identifier.
        """
        return self._id

    def get_mode(self) -> TravelMode:
        """Return the transport mode.

        Receives: nothing.
        Returns:
            TravelMode: FOOT or MOTO.
        """
        return self._mode

    def get_purpose(self) -> TripPurpose:
        """Return why the group travels.

        Receives: nothing.
        Returns:
            TripPurpose: transport, repair outbound or repair return.
        """
        return self._purpose

    def get_job_id(self) -> Optional[str]:
        """Return the repair job of a crew walk.

        Receives: nothing.
        Returns:
            Optional[str]: job id, or None for soldier transports.
        """
        return self._job_id

    def get_units(self) -> list:
        """Return the units that travel.

        Receives: nothing.
        Returns:
            list[Soldier | Engineer]: copy.
        """
        return list(self._units)

    def get_origin(self):
        """Return where the operation started.

        Receives: nothing.
        Returns:
            VertexGE: origin.
        """
        return self._origin

    def get_destination(self):
        """Return where the operation ends.

        Receives: nothing.
        Returns:
            VertexGE: destination.
        """
        return self._destination

    def get_status(self) -> TripStatus:
        """Return the state of the operation.

        Receives: nothing.
        Returns:
            TripStatus: MOVING, STALLED or COMPLETED.
        """
        return self._status

    def get_current_vertex(self):
        """Return the vertex where it is, or the one it left while on an edge.

        Receives: nothing.
        Returns:
            VertexGE: current vertex.
        """
        return self._current

    def get_edge(self):
        """Return the edge being crossed.

        Receives: nothing.
        Returns:
            Optional[EdgeGE]: current edge, or None when standing at a vertex.
        """
        return self._edge

    def get_target(self):
        """Return the vertex at the end of the current edge.

        Receives: nothing.
        Returns:
            Optional[VertexGE]: next vertex, or None when standing.
        """
        return self._target

    def get_departure(self) -> Optional[float]:
        """Return when the current edge was entered.

        Receives: nothing.
        Returns:
            Optional[float]: time, or None when standing.
        """
        return self._departure

    def get_arrival_time(self) -> Optional[float]:
        """Return when the current edge will be completed.

        Receives: nothing.
        Returns:
            Optional[float]: time, or None when standing.
        """
        return self._arrival

    def get_remaining_edges(self) -> list:
        """Return the edges still pending after the current one.

        Receives: nothing.
        Returns:
            list[EdgeGE]: in route order.
        """
        return [edge for edge, _ in self._remaining]

    def get_route_ids(self) -> list:
        """Return the vertex ids of the route still to travel.

        Receives: nothing.
        Returns:
            list[str]: current vertex, the target of the current edge (if
            moving) and every pending vertex, in order. The interface draws
            it as the planned route.
        """
        route = [self._current.get_id()]
        if self._target is not None:
            route.append(self._target.get_id())
        route.extend(vertex.get_id() for _, vertex in self._remaining)
        return route

    def get_remaining_time(self) -> float:
        """Return the travel time of the pending legs (without the current one).

        Receives: nothing.
        Returns:
            float: sum of the mode time of every pending edge.
        """
        return sum(self._time_of(edge) for edge, _ in self._remaining)

    def get_estimated_arrival(self) -> Optional[float]:
        """Return when it will reach its destination if nothing changes.

        Receives: nothing.
        Returns:
            Optional[float]: arrival of the current edge plus the time of the
            pending legs, or None when it is not moving (stalled or done).
        """
        if self._arrival is None:
            return None
        return self._arrival + self.get_remaining_time()

    def is_at_destination(self) -> bool:
        """Tell whether it is standing at its destination.

        Receives: nothing.
        Returns:
            bool: True if no edge is being crossed and the current vertex is
            the destination.
        """
        return self._edge is None and self._current is self._destination

    def position(self, now: float) -> tuple:
        """Return where the soldiers of the operation are.

        Receives:
            now: time to evaluate.
        Returns:
            tuple[float, float]: the current vertex coordinates, or the
            interpolated point on the edge (constant speed).
        """
        if self._edge is None:
            return self._current.get_coordinates()
        return point_along_segment(
            self._current.get_coordinates(),
            self._target.get_coordinates(),
            self._departure,
            self._arrival - self._departure,
            now,
        )

    # ----- state changes (used by traslado/funciones and simulacion/funciones) -----

    def replan(self, route) -> None:
        """Replace the pending legs with a new route from the current vertex.

        Receives:
            route: PathResult that starts at the current vertex.
        Returns:
            None.
        Raises:
            ValueError: if it is crossing an edge or the route starts elsewhere.
        """
        if self._edge is not None:
            raise ValueError(f"trip {self._id} cannot change its route inside an edge")
        if route.vertices[0] is not self._current:
            raise ValueError(f"route of trip {self._id} must start at {self._current.get_id()}")
        pending = queue()
        for edge, vertex in zip(route.edges, route.vertices[1:]):
            pending.enqueue((edge, vertex))
        self._remaining = pending

    def peek_next_edge(self):
        """Return the next pending edge without consuming it.

        Receives: nothing.
        Returns:
            Optional[EdgeGE]: next edge, or None if nothing is pending.
        """
        return None if self._remaining.is_empty() else self._remaining.peek()[0]

    def start_leg(self, now: float) -> None:
        """Enter the next pending edge.

        Receives:
            now: departure time.
        Returns:
            None.
        How it works:
            Takes the next (edge, vertex) of the queue; the arrival is
            now + time of the edge for the mode. Once inside, the edge is
            completed even if it stops being available later (point 7: only
            those that did not enter the affected edge recalculate).
        Raises:
            ValueError: if it is already on an edge or nothing is pending.
        """
        departure = validate_non_negative(now, "now")
        if self._edge is not None:
            raise ValueError(f"trip {self._id} is already crossing an edge")
        if self._remaining.is_empty():
            raise ValueError(f"trip {self._id} has no pending edge")
        self._edge, self._target = self._remaining.dequeue()
        self._departure = departure
        self._arrival = departure + self._time_of(self._edge)
        self._status = TripStatus.MOVING

    def finish_leg(self):
        """Complete the current edge.

        Receives: nothing.
        Returns:
            VertexGE: the vertex reached.
        Raises:
            ValueError: if it is not crossing an edge.
        """
        if self._edge is None:
            raise ValueError(f"trip {self._id} is not crossing an edge")
        self._current = self._target
        self._edge = self._target = None
        self._departure = self._arrival = None
        return self._current

    def stall(self) -> None:
        """Stop at the current vertex because no route exists.

        Receives: nothing.
        Returns:
            None.
        Raises:
            ValueError: if it is crossing an edge.
        """
        if self._edge is not None:
            raise ValueError(f"trip {self._id} cannot stop inside an edge")
        self._status = TripStatus.STALLED

    def complete(self) -> None:
        """Mark the operation as finished at its destination.

        Receives: nothing.
        Returns:
            None.
        Raises:
            ValueError: if it is not standing at the destination.
        """
        if not self.is_at_destination():
            raise ValueError(f"trip {self._id} is not at its destination")
        self._status = TripStatus.COMPLETED
