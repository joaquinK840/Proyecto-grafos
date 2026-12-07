if __package__.startswith("backend."):
    from ..estructurasAux.queue.queue import queue
    from ..estructurasAux.registry.registry import Registry
    from .repair_settings import RepairSettings
    from .funciones.missing_engineers import missing_engineers
else:
    from core.estructurasAux.queue.queue import queue
    from core.estructurasAux.registry.registry import Registry
    from core.reparacion.repair_settings import RepairSettings
    from core.reparacion.funciones.missing_engineers import missing_engineers


class RepairBoard:
    """Everything about rebuilding destroyed bridges in one confrontation.

    It groups the reconstruction rules, the bought engineers, the FIFO queue
    of destroyed bridges waiting for a crew and the repairs in progress, so
    ``Simulation`` does not hold them one by one.
    """

    def __init__(self, settings: RepairSettings):
        """Create a board with no engineers, no queue and no jobs.

        Receives:
            settings: RepairSettings (rebuild time, crew size, engineer cost).
        Returns:
            None.
        """
        self._settings = settings
        self._engineers = Registry("engineer")
        self._jobs = Registry("repair")
        self._queue = queue()

    def get_settings(self) -> RepairSettings:
        """Return the reconstruction rules.

        Receives: nothing.
        Returns:
            RepairSettings: rules of the scenario.
        """
        return self._settings

    def get_engineers(self) -> Registry:
        """Return the bought engineers.

        Receives: nothing.
        Returns:
            Registry: engineers by id.
        """
        return self._engineers

    def get_jobs(self) -> Registry:
        """Return the repairs in progress.

        Receives: nothing.
        Returns:
            Registry: RepairJob by id.
        """
        return self._jobs

    def get_queue(self):
        """Return the FIFO queue of bridges waiting for a crew.

        Receives: nothing.
        Returns:
            queue: the live queue (consumed by ``dispatch_repairs``).
        """
        return self._queue

    def queued_bridges(self) -> list:
        """Return the bridges waiting for a crew, front first.

        Receives: nothing.
        Returns:
            list[EdgeGE]: queued bridges.
        """
        return list(self._queue)

    def idle_engineers(self) -> list:
        """Return the engineers waiting at the base, ordered by id.

        Receives: nothing.
        Returns:
            list[Engineer]: available engineers (the first N form a crew).
        """
        return sorted((engineer for engineer in self._engineers if engineer.is_available()),
                      key=lambda engineer: engineer.get_id())

    def missing_engineers(self) -> int:
        """Return how many engineers must be bought to start the next repair.

        Receives: nothing.
        Returns:
            int: see ``funciones.missing_engineers`` (0 when nothing waits).
        """
        return missing_engineers(len(self.queued_bridges()), len(self.idle_engineers()),
                                 self._settings.crew_size)

    def queue_position(self, bridge_id: str):
        """Return the place of a bridge in the repair queue.

        Receives:
            bridge_id: bridge to look for.
        Returns:
            Optional[int]: 1-based place, or None if it is not queued.
        """
        ids = [bridge.get_id() for bridge in self._queue]
        return ids.index(bridge_id) + 1 if bridge_id in ids else None

    def job_for_bridge(self, bridge_id: str):
        """Return the repair in progress of a bridge.

        Receives:
            bridge_id: bridge to look for.
        Returns:
            Optional[RepairJob]: its job, or None.
        """
        return next((job for job in self._jobs if job.get_bridge().get_id() == bridge_id), None)

    def job_for_engineer(self, engineer_id: str):
        """Return the repair an engineer is working on.

        Receives:
            engineer_id: engineer to look for.
        Returns:
            Optional[RepairJob]: its job, or None when waiting at the base.
        """
        return next((job for job in self._jobs if engineer_id in job.get_engineer_ids()), None)
