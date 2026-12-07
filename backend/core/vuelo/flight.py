from typing import Optional

if __package__.startswith("backend."):
    from ..helicoptero.helicopter import Helicopter
    from ..estructurasAux.queue.queue import queue
    from ..vertice.GE.vertexGE import VertexGE
    from .flight_status import FlightStatus
    from .flight_stop import FlightStop, FlightStopKind
    from .funciones.estimated_flight_arrival import estimated_flight_arrival
    from .funciones.leg_duration import leg_duration
    from ...utils.number_validator import validate_identifier
else:
    from core.helicoptero.helicopter import Helicopter
    from core.estructurasAux.queue.queue import queue
    from core.vertice.GE.vertexGE import VertexGE
    from core.vuelo.flight_status import FlightStatus
    from core.vuelo.flight_stop import FlightStop, FlightStopKind
    from core.vuelo.funciones.estimated_flight_arrival import estimated_flight_arrival
    from core.vuelo.funciones.leg_duration import leg_duration
    from utils.number_validator import validate_identifier


# Stage of the operation while flying towards each kind of stop.
_STATUS_BY_STOP_KIND = {
    FlightStopKind.PICKUP: FlightStatus.APPROACHING,
    FlightStopKind.TOWER: FlightStatus.IN_FLIGHT,
    FlightStopKind.BASE: FlightStatus.RETURNING,
}


class Flight:
    """One paid helicopter operation: approach, pickup, distribution and return.

    The whole itinerary is decided when the flight is authorized (with its
    tower places reserved), so it is kept as a FIFO ``queue`` of
    ``FlightStop`` consumed one stop at a time. The flight stores the
    passengers, who is on board and which tower place each one holds; the
    timing of the leg being flown lives in the helicopter (``Leg``), and the
    durations come from ``funciones/``.
    """

    def __init__(self, flight_id: str, helicopter: Helicopter, passengers: list,
                 origin: VertexGE, destination: VertexGE, stops: list,
                 reserved_towers: dict):
        """Create an authorized operation that has not taken off yet.

        Receives:
            flight_id: unique identifier (``flight-01``).
            helicopter: Helicopter already dispatched for it.
            passengers: Soldier list to collect.
            origin: pickup GE vertex.
            destination: tower chosen by the player.
            stops: FlightStop itinerary (pickup, towers, base).
            reserved_towers: {soldier_id: Tower} place reserved per passenger.
        Returns:
            None.
        """
        self._id = validate_identifier(flight_id, "flight_id")
        self._helicopter = helicopter
        self._passengers = list(passengers)
        self._origin = origin
        self._destination = destination
        self._stops = queue()
        for stop in stops:
            self._stops.enqueue(stop)
        self._reserved_towers = dict(reserved_towers)
        self._onboard = []
        self._current_stop: Optional[FlightStop] = None
        self._status = FlightStatus.APPROACHING

    def get_id(self) -> str:
        """Return the flight identifier.

        Receives: nothing.
        Returns:
            str: identifier.
        """
        return self._id

    def get_helicopter(self) -> Helicopter:
        """Return the aircraft of the operation.

        Receives: nothing.
        Returns:
            Helicopter: the aircraft.
        """
        return self._helicopter

    def get_passengers(self) -> list:
        """Return every soldier of the operation.

        Receives: nothing.
        Returns:
            list[Soldier]: copy, in request order.
        """
        return list(self._passengers)

    def get_onboard_soldiers(self) -> list:
        """Return the soldiers currently on board.

        Receives: nothing.
        Returns:
            list[Soldier]: copy (empty before the pickup).
        """
        return list(self._onboard)

    def get_origin(self) -> VertexGE:
        """Return the pickup position.

        Receives: nothing.
        Returns:
            VertexGE: origin.
        """
        return self._origin

    def get_destination(self) -> VertexGE:
        """Return the tower chosen by the player.

        Receives: nothing.
        Returns:
            VertexGE: destination.
        """
        return self._destination

    def get_current_stop(self) -> Optional[FlightStop]:
        """Return the stop it is flying to.

        Receives: nothing.
        Returns:
            Optional[FlightStop]: the stop, or None between legs.
        """
        return self._current_stop

    def get_arrival_time(self) -> Optional[float]:
        """Return when it reaches the stop it is flying to.

        Receives: nothing.
        Returns:
            Optional[float]: arrival of the helicopter leg, or None.
        """
        leg = self._helicopter.get_leg()
        return None if leg is None else leg.arrival

    def get_status(self) -> FlightStatus:
        """Return the stage of the operation.

        Receives: nothing.
        Returns:
            FlightStatus: current stage.
        """
        return self._status

    def get_planned_tower_ids(self) -> list:
        """Return the towers still to visit, in order.

        Receives: nothing.
        Returns:
            list[str]: tower ids of the pending stops.
        """
        return [stop.vertex.get_id() for stop in self._pending_stops()
                if stop.kind is FlightStopKind.TOWER]

    def get_reserved_towers(self) -> dict:
        """Return the tower place held by each passenger not yet unloaded.

        Receives: nothing.
        Returns:
            dict[str, Tower]: copy.
        """
        return dict(self._reserved_towers)

    def has_soldier_in_operation(self, soldier_id: str) -> bool:
        """Tell whether a soldier still belongs to this operation.

        Receives:
            soldier_id: soldier to look for.
        Returns:
            bool: before the pickup, if it is a passenger; after it, if it is
            still on board.
        """
        group = self._passengers if self._status is FlightStatus.APPROACHING else self._onboard
        return any(soldier.get_id() == soldier_id for soldier in group)

    def position(self, now: float) -> tuple:
        """Return where the operation is (the helicopter position).

        Receives:
            now: time to evaluate.
        Returns:
            tuple[float, float]: point on the plane.
        """
        return self._helicopter.position(now)

    def next_leg(self, now: float) -> FlightStop:
        """Take off towards the next stop of the itinerary.

        Receives:
            now: departure time.
        Returns:
            FlightStop: the stop it is flying to.
        How it works:
            Takes the next stop of the queue, asks the helicopter to fly
            there for ``leg_duration`` seconds and sets the stage of the
            operation from the kind of stop.
        Raises:
            ValueError: if it is already flying a leg or nothing is pending.
        """
        if self._current_stop is not None:
            raise ValueError(f"flight {self._id} is already crossing a leg")
        if self._stops.is_empty():
            raise ValueError(f"flight {self._id} has no remaining stops")
        stop = self._stops.dequeue()
        duration = leg_duration(self._helicopter.get_position(), stop.vertex,
                                self._helicopter.get_speed())
        self._helicopter.start_leg(stop.vertex, now, duration)
        self._current_stop = stop
        self._status = _STATUS_BY_STOP_KIND[stop.kind]
        return stop

    def finish_leg(self) -> FlightStop:
        """Land at the stop it was flying to.

        Receives: nothing.
        Returns:
            FlightStop: the stop reached.
        Raises:
            ValueError: if it was not flying a leg.
        """
        if self._current_stop is None:
            raise ValueError(f"flight {self._id} is not crossing a leg")
        stop = self._current_stop
        self._helicopter.arrive()
        self._current_stop = None
        return stop

    def board(self) -> list:
        """Take every passenger on board at the pickup.

        Receives: nothing.
        Returns:
            list[Soldier]: the soldiers now on board.
        Raises:
            ValueError: if the passengers were already collected.
        """
        if self._status is not FlightStatus.APPROACHING:
            raise ValueError(f"flight {self._id} has already collected its passengers")
        self._onboard = list(self._passengers)
        self._status = FlightStatus.IN_FLIGHT
        return list(self._onboard)

    def unload(self, soldier_ids: tuple) -> list:
        """Take some soldiers off the aircraft.

        Receives:
            soldier_ids: soldiers to unload (from the stop).
        Returns:
            list[Soldier]: the unloaded soldiers; they no longer hold a
            reserved tower place in this flight.
        Raises:
            ValueError: if one of them is not on board.
        """
        unloaded = []
        for soldier_id in soldier_ids:
            soldier = next((unit for unit in self._onboard if unit.get_id() == soldier_id), None)
            if soldier is None:
                raise ValueError(f"soldier {soldier_id} is not onboard flight {self._id}")
            self._onboard.remove(soldier)
            unloaded.append(soldier)
            self._reserved_towers.pop(soldier_id, None)
        return unloaded

    def finish(self) -> None:
        """Mark the operation as completed.

        Receives: nothing.
        Returns:
            None.
        Raises:
            ValueError: if stops are pending or someone is still on board.
        """
        if self._pending_stops() or self._onboard:
            raise ValueError(f"flight {self._id} still has work to complete")
        self._status = FlightStatus.COMPLETED

    def cancel(self) -> list:
        """Close the operation early (the confrontation ended).

        Receives: nothing.
        Returns:
            list[Soldier]: soldiers that were on board.
        """
        self._status = FlightStatus.CANCELLED
        self._current_stop = None
        remaining = list(self._onboard)
        self._onboard.clear()
        return remaining

    def estimated_arrival(self) -> Optional[float]:
        """Return when the whole operation ends if nothing changes.

        Receives: nothing.
        Returns:
            Optional[float]: see ``funciones.estimated_flight_arrival``.
        """
        return estimated_flight_arrival(self._helicopter.get_leg(), list(self._stops),
                                        self._helicopter.get_speed())

    def remaining_route_ids(self) -> list:
        """Return the vertex ids still to visit.

        Receives: nothing.
        Returns:
            list[str]: current target first, then every pending stop.
        """
        return [stop.vertex.get_id() for stop in self._pending_stops()]

    def _pending_stops(self) -> list:
        """Return the stop being flown to plus the ones still queued.

        Receives: nothing.
        Returns:
            list[FlightStop]: in itinerary order.
        """
        current = [] if self._current_stop is None else [self._current_stop]
        return current + list(self._stops)
