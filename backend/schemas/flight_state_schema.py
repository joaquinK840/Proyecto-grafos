from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.vuelo.flight import Flight
else:
    from core.vuelo.flight import Flight


class FlightStateResponse(BaseModel):
    """API representation of an active helicopter operation (point 9).

    Attributes:
        id: flight id.
        helicopter_id: aircraft serving it.
        status: approaching, in_flight or returning.
        unit_ids: every passenger of the operation.
        onboard_ids: passengers currently on board.
        origin_id / destination_id: pickup and chosen tower.
        route: vertex ids still to visit.
        next_vertex_id: stop it flies to (None between legs).
        arrival_time: estimated end of the whole operation.
        planned_tower_ids: towers still to visit, in order.
        x, y: position now.
    """

    id: str
    helicopter_id: str
    status: str
    unit_ids: list[str]
    onboard_ids: list[str]
    origin_id: str
    destination_id: str
    route: list[str]
    next_vertex_id: Optional[str]
    arrival_time: Optional[float]
    planned_tower_ids: list[str]
    x: float
    y: float

    @classmethod
    def from_entity(cls, flight: Flight, now: float) -> "FlightStateResponse":
        """Build the response from a core flight.

        Receives:
            flight: Flight.
            now: current logical time (for the position).
        Returns:
            FlightStateResponse: serializable representation.
        """
        stop = flight.get_current_stop()
        x, y = flight.position(now)
        return cls(
            id=flight.get_id(),
            helicopter_id=flight.get_helicopter().get_id(),
            status=flight.get_status().value,
            unit_ids=[soldier.get_id() for soldier in flight.get_passengers()],
            onboard_ids=[soldier.get_id() for soldier in flight.get_onboard_soldiers()],
            origin_id=flight.get_origin().get_id(),
            destination_id=flight.get_destination().get_id(),
            route=flight.remaining_route_ids(),
            next_vertex_id=None if stop is None else stop.vertex.get_id(),
            arrival_time=flight.estimated_arrival(),
            planned_tower_ids=flight.get_planned_tower_ids(),
            x=x,
            y=y,
        )
