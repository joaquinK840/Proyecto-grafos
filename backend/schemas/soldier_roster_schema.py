from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.tropa.soldier import Soldier
else:
    from core.tropa.soldier import Soldier


class SoldierRosterResponse(BaseModel):
    """API representation of where a bought soldier is.

    The combat data of the stationed soldiers is in ``SoldierStateResponse``
    inside each tower; this one lists every soldier, wherever it is, so the
    interface can offer them for transport orders.

    Attributes:
        id: soldier id.
        type: specialty.
        status: at_base, at_position, in_transit or in_tower.
        location_id: GE vertex where it stands (None in transit).
        trip_id: transport it belongs to (None when not in transit).
    """

    id: str
    type: str
    status: str
    location_id: Optional[str]
    trip_id: Optional[str]
    flight_id: Optional[str]

    @classmethod
    def from_entity(cls, soldier: Soldier, trip_id: Optional[str],
                    flight_id: Optional[str] = None) -> "SoldierRosterResponse":
        """Build the response from a core soldier.

        Receives:
            soldier: Soldier.
            trip_id: id of its active transport, or None.
        Returns:
            SoldierRosterResponse: serializable representation.
        """
        return cls(
            id=soldier.get_id(),
            type=soldier.get_type().value,
            status=soldier.get_status().value,
            location_id=soldier.get_location_id(),
            trip_id=trip_id,
            flight_id=flight_id,
        )
