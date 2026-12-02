from typing import Optional

if __package__.startswith("backend."):
    from ..core.simulacion.simulation import Simulation
    from ..domain.simulation_errors import SimulationNotCreatedError
else:
    from core.simulacion.simulation import Simulation
    from domain.simulation_errors import SimulationNotCreatedError


class SimulationRepository:
    """In-memory storage of the current confrontation.

    Same role as ``ScenarioRepository``: services receive it through their
    constructor, so it can be replaced without touching them. It also
    remembers which scenario the confrontation was built from, so loading a
    different scenario automatically invalidates the old confrontation.
    """

    def __init__(self):
        """Create an empty repository.

        Receives: nothing.
        Returns:
            None.
        """
        self._current: Optional[Simulation] = None
        self._source = None

    def save(self, simulation: Simulation, source) -> None:
        """Store a confrontation as the current one, replacing the previous.

        Receives:
            simulation: new confrontation.
            source: Scenario it was built from.
        Returns:
            None.
        """
        self._current = simulation
        self._source = source

    def get_current(self, source) -> Simulation:
        """Return the confrontation built from a given scenario.

        Receives:
            source: the scenario currently loaded.
        Returns:
            Simulation: the stored confrontation.
        How it works:
            The scenario is compared by identity: after loading another
            scenario the old confrontation no longer matches its graphs, so
            it is reported as missing and a new one must be created.
        Raises:
            SimulationNotCreatedError: if none exists for that scenario.
        """
        if self._current is None or self._source is not source:
            raise SimulationNotCreatedError("no simulation has been created for the loaded scenario")
        return self._current


simulation_repository = SimulationRepository()
