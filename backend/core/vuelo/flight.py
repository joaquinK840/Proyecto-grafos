from typing import Optional

if __package__.startswith("backend."):
    from ..helicoptero.helicopter import Helicopter
    from ..estructurasAux.queue.queue import queue
    from ..tropa.soldier import Soldier
    from ...utils.number_validator import validate_identifier
    from ..vertice.GE.vertexGE import VertexGE
    from .flight_status import FlightStatus
    from .flight_stop import FlightStop, FlightStopKind
    from ...utils.geometry import euclidean_distance
else:
    from core.helicoptero.helicopter import Helicopter
    from core.estructurasAux.queue.queue import queue
    from core.tropa.soldier import Soldier
    from utils.number_validator import validate_identifier
    from core.vertice.GE.vertexGE import VertexGE
    from core.vuelo.flight_status import FlightStatus
    from core.vuelo.flight_stop import FlightStop, FlightStopKind
    from utils.geometry import euclidean_distance


class Flight:
    """One paid helicopter operation, including approach, distribution and return."""

    def __init__(self, flight_id: str, helicopter: Helicopter, passengers: list[Soldier],
                 origin: VertexGE, destination: VertexGE, stops: list[FlightStop],
                 reserved_towers: dict):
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
        self._picked_up = False
        self._current_stop: Optional[FlightStop] = None
        self._departure: Optional[float] = None
        self._arrival: Optional[float] = None
        self._status = FlightStatus.APPROACHING

    def get_id(self) -> str:
        return self._id

    def get_helicopter(self) -> Helicopter:
        return self._helicopter

    def get_passengers(self) -> list[Soldier]:
        return list(self._passengers)

    def get_onboard_soldiers(self) -> list[Soldier]:
        return list(self._onboard)

    def get_origin(self) -> VertexGE:
        return self._origin

    def get_destination(self) -> VertexGE:
        return self._destination

    def get_current_stop(self) -> Optional[FlightStop]:
        return self._current_stop

    def get_arrival_time(self) -> Optional[float]:
        return self._arrival

    def get_status(self) -> FlightStatus:
        return self._status

    def is_picked_up(self) -> bool:
        return self._picked_up

    def get_planned_tower_ids(self) -> list[str]:
        stops = list(self._stops)
        if self._current_stop is not None:
            stops.insert(0, self._current_stop)
        return [stop.vertex.get_id() for stop in stops if stop.kind is FlightStopKind.TOWER]

    def get_reserved_towers(self) -> dict:
        return dict(self._reserved_towers)

    def has_soldier_in_operation(self, soldier_id: str) -> bool:
        if not self._picked_up:
            return any(soldier.get_id() == soldier_id for soldier in self._passengers)
        return any(soldier.get_id() == soldier_id for soldier in self._onboard)

    def position(self, now: float) -> tuple[float, float]:
        return self._helicopter.position(now)

    def next_leg(self, now: float) -> FlightStop:
        if self._current_stop is not None:
            raise ValueError(f"flight {self._id} is already crossing a leg")
        if self._stops.is_empty():
            raise ValueError(f"flight {self._id} has no remaining stops")
        stop = self._stops.dequeue()
        start = self._helicopter.get_position()
        distance = euclidean_distance(start.get_coordinates(), stop.vertex.get_coordinates())
        duration = distance / self._helicopter.get_speed()
        self._current_stop = stop
        self._departure = now
        self._arrival = now + duration
        if stop.kind is FlightStopKind.PICKUP:
            self._status = FlightStatus.APPROACHING
        elif stop.kind is FlightStopKind.BASE:
            self._status = FlightStatus.RETURNING
        else:
            self._status = FlightStatus.IN_FLIGHT
        self._helicopter.start_leg(stop.vertex, now, self._arrival)
        return stop

    def finish_leg(self):
        if self._current_stop is None:
            raise ValueError(f"flight {self._id} is not crossing a leg")
        stop = self._current_stop
        self._helicopter.arrive()
        self._current_stop = None
        self._departure = None
        self._arrival = None
        return stop

    def board(self) -> list:
        if self._picked_up:
            raise ValueError(f"flight {self._id} has already collected its passengers")
        self._picked_up = True
        self._onboard = list(self._passengers)
        self._status = FlightStatus.IN_FLIGHT
        return list(self._onboard)

    def unload(self, soldier_ids: tuple[str, ...]) -> list:
        unloaded = []
        for soldier_id in soldier_ids:
            soldier = next(
                (unit for unit in self._onboard if unit.get_id() == soldier_id), None,
            )
            if soldier is None:
                raise ValueError(f"soldier {soldier_id} is not onboard flight {self._id}")
            self._onboard.remove(soldier)
            unloaded.append(soldier)
            self._reserved_towers.pop(soldier_id, None)
        return unloaded

    def finish(self) -> None:
        if not self._stops.is_empty() or self._current_stop is not None or self._onboard:
            raise ValueError(f"flight {self._id} still has work to complete")
        self._status = FlightStatus.COMPLETED

    def cancel(self) -> list:
        self._status = FlightStatus.CANCELLED
        self._current_stop = None
        self._departure = None
        self._arrival = None
        remaining = list(self._onboard)
        self._onboard.clear()
        return remaining

    def estimated_arrival(self) -> Optional[float]:
        if self._arrival is None or self._current_stop is None:
            return None
        position = self._current_stop.vertex.get_coordinates()
        remaining_time = 0.0
        for stop in self._stops:
            distance = euclidean_distance(position, stop.vertex.get_coordinates())
            remaining_time += distance / self._helicopter.get_speed()
            position = stop.vertex.get_coordinates()
        return self._arrival + remaining_time

    def remaining_route_ids(self) -> list[str]:
        route = []
        if self._current_stop is not None:
            route.append(self._current_stop.vertex.get_id())
        route.extend(stop.vertex.get_id() for stop in self._stops)
        return route
