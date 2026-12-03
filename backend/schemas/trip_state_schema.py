from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.traslado.trip import Trip
else:
    from core.traslado.trip import Trip


class TripStateResponse(BaseModel):
    """API representation of an active ground trip: a soldier transport
    (point 7) or the walk of a repair crew (point 8).

    Attributes:
        id: trip id.
        purpose: "transport", "repair_outbound" or "repair_return".
        job_id: repair job of a crew walk (None for transports).
        mode: "foot" or "moto".
        unit_ids: soldiers or engineers that travel.
        origin_id / destination_id: where it started and where it goes.
        status: "moving" or "stalled".
        current_vertex_id: vertex where it stands, or the one it left.
        edge_id: GE edge being crossed (None when stalled).
        next_vertex_id: end of that edge (None when stalled).
        route: vertex ids still to travel, from the current vertex.
        arrival_time: estimated arrival at the destination (None when
            stalled).
        x, y: interpolated position now.
    """

    id: str
    purpose: str
    job_id: Optional[str]
    mode: str
    unit_ids: list[str]
    origin_id: str
    destination_id: str
    status: str
    current_vertex_id: str
    edge_id: Optional[str]
    next_vertex_id: Optional[str]
    route: list[str]
    arrival_time: Optional[float]
    x: float
    y: float

    @classmethod
    def from_entity(cls, trip: Trip, now: float) -> "TripStateResponse":
        """Build the response from a core transport.

        Receives:
            trip: Trip.
            now: current logical time (for the position).
        Returns:
            TripStateResponse: serializable representation.
        """
        x, y = trip.position(now)
        edge = trip.get_edge()
        target = trip.get_target()
        return cls(
            id=trip.get_id(),
            purpose=trip.get_purpose().value,
            job_id=trip.get_job_id(),
            mode=trip.get_mode().value,
            unit_ids=[unit.get_id() for unit in trip.get_units()],
            origin_id=trip.get_origin().get_id(),
            destination_id=trip.get_destination().get_id(),
            status=trip.get_status().value,
            current_vertex_id=trip.get_current_vertex().get_id(),
            edge_id=None if edge is None else edge.get_id(),
            next_vertex_id=None if target is None else target.get_id(),
            route=trip.get_route_ids(),
            arrival_time=trip.get_estimated_arrival(),
            x=x,
            y=y,
        )
