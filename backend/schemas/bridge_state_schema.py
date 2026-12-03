from typing import Optional

from pydantic import BaseModel


class BridgeStateResponse(BaseModel):
    """API representation of a GE bridge during the confrontation (point 8).

    Attributes:
        id: edge id.
        v1 / v2: ids of its ends.
        current_resistance / max_resistance: resistance now and when intact.
        destroyed: True while its resistance is zero.
        queue_position: 1-based place in the repair queue (None if not
            queued).
        repair_status: travelling, repairing or returning when a crew is
            assigned (None otherwise).
        repair_site: end of the bridge where the crew works.
        engineer_ids: crew assigned to it.
        crew_arrival: estimated arrival of the crew at the bridge.
        rebuild_at: time the bridge is restored (while repairing).
    """

    id: str
    v1: str
    v2: str
    current_resistance: int
    max_resistance: int
    destroyed: bool
    queue_position: Optional[int]
    repair_status: Optional[str]
    repair_site: Optional[str]
    engineer_ids: list[str]
    crew_arrival: Optional[float]
    rebuild_at: Optional[float]

    @classmethod
    def from_entity(cls, bridge, queue_position: Optional[int], job,
                    crew_trip) -> "BridgeStateResponse":
        """Build the response from a core bridge and its repair, if any.

        Receives:
            bridge: EdgeGE of type BRIDGE.
            queue_position: place in the repair queue, or None.
            job: RepairJob assigned to it, or None.
            crew_trip: Trip of that crew while it walks, or None.
        Returns:
            BridgeStateResponse: serializable representation.
        """
        v1, v2 = bridge.get_endpoints()
        return cls(
            id=bridge.get_id(),
            v1=v1.get_id(),
            v2=v2.get_id(),
            current_resistance=bridge.get_current_resistance(),
            max_resistance=bridge.get_max_resistance(),
            destroyed=bridge.is_destroyed(),
            queue_position=queue_position,
            repair_status=None if job is None else job.get_status().value,
            repair_site=None if job is None else job.get_site().get_id(),
            engineer_ids=[] if job is None else [e.get_id() for e in job.get_engineers()],
            crew_arrival=None if crew_trip is None else crew_trip.get_estimated_arrival(),
            rebuild_at=None if job is None else job.get_rebuild_at(),
        )
