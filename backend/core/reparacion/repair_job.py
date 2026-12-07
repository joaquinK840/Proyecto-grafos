from typing import Optional

if __package__.startswith("backend."):
    from .repair_status import RepairStatus
    from ...utils.number_validator import validate_identifier, validate_non_negative
else:
    from core.reparacion.repair_status import RepairStatus
    from utils.number_validator import validate_identifier, validate_non_negative


class RepairJob:
    """One repair of a destroyed bridge by a crew of engineers.

    It lives from the dispatch (the crew leaves the base) until the crew is
    back at the base. It only stores state; the steps are driven by the
    simulation functions (dispatch, arrival, reconstruction, return).

    State:
        id, bridge (EdgeGE), site (VertexGE, the end of the bridge where the
        crew works), engineers, status (RepairStatus), rebuild_at (time the
        bridge is restored, once the work started) and trip_id (walk in
        progress, if any).
    """

    def __init__(self, job_id: str, bridge, site, engineers: list):
        """Create a job whose crew is about to leave the base.

        Receives:
            job_id: unique identifier (``repair-01``).
            bridge: destroyed EdgeGE.
            site: VertexGE, end of the bridge where the crew will work.
            engineers: Engineer list of the crew (N people).
        Returns:
            None.
        Raises:
            TypeError / ValueError: if the id is invalid or there is no crew.
        """
        if not engineers:
            raise ValueError("a repair needs at least one engineer")
        self._id = validate_identifier(job_id, "job_id")
        self._bridge = bridge
        self._site = site
        self._engineers = list(engineers)
        self._status = RepairStatus.TRAVELLING
        self._rebuild_at: Optional[float] = None
        self._trip_id: Optional[str] = None

    def get_id(self) -> str:
        """Return the job identifier.

        Receives: nothing.
        Returns:
            str: identifier.
        """
        return self._id

    def get_bridge(self):
        """Return the bridge being repaired.

        Receives: nothing.
        Returns:
            EdgeGE: the bridge.
        """
        return self._bridge

    def get_site(self):
        """Return where the crew works.

        Receives: nothing.
        Returns:
            VertexGE: end of the bridge.
        """
        return self._site

    def get_engineers(self) -> list:
        """Return the crew.

        Receives: nothing.
        Returns:
            list[Engineer]: copy.
        """
        return list(self._engineers)

    def get_engineer_ids(self) -> list:
        """Return the ids of the crew.

        Receives: nothing.
        Returns:
            list[str]: engineer ids, for logs and API views.
        """
        return [engineer.get_id() for engineer in self._engineers]

    def get_status(self) -> RepairStatus:
        """Return the stage of the job.

        Receives: nothing.
        Returns:
            RepairStatus: current stage.
        """
        return self._status

    def get_rebuild_at(self) -> Optional[float]:
        """Return when the bridge is restored.

        Receives: nothing.
        Returns:
            Optional[float]: time, or None before the work starts.
        """
        return self._rebuild_at

    def get_trip_id(self) -> Optional[str]:
        """Return the walk in progress.

        Receives: nothing.
        Returns:
            Optional[str]: trip id, or None while working.
        """
        return self._trip_id

    def set_trip(self, trip_id: Optional[str]) -> None:
        """Remember the walk of the crew.

        Receives:
            trip_id: id of the Trip, or None when not walking.
        Returns:
            None.
        """
        self._trip_id = trip_id

    def start_work(self, rebuild_at: float) -> None:
        """Mark that the crew is working.

        Receives:
            rebuild_at: time the bridge will be restored.
        Returns:
            None.
        Raises:
            ValueError: if the crew is not travelling to the bridge.
        """
        if self._status is not RepairStatus.TRAVELLING:
            raise ValueError(f"repair {self._id} cannot start in stage {self._status.value}")
        self._rebuild_at = validate_non_negative(rebuild_at, "rebuild_at")
        self._status = RepairStatus.REPAIRING
        self._trip_id = None

    def start_return(self) -> None:
        """Mark that the bridge is rebuilt and the crew goes back.

        Receives: nothing.
        Returns:
            None.
        Raises:
            ValueError: if the crew was not working.
        """
        if self._status is not RepairStatus.REPAIRING:
            raise ValueError(f"repair {self._id} cannot return in stage {self._status.value}")
        self._status = RepairStatus.RETURNING
