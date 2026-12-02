if __package__.startswith("backend."):
    from ...core.simulacion.simulation import Simulation
    from ...core.tropa.soldier_type import SoldierType
    from ...repository.scenario_repository import ScenarioRepository, scenario_repository
    from ...repository.simulation_repository import SimulationRepository, simulation_repository
    from ..elevated_graph.funciones.plan_towers import plan_towers
    from .funciones.advance_simulation import advance_simulation
    from .funciones.create_simulation import create_simulation
    from .funciones.place_soldier import place_soldier
    from .funciones.remove_soldier import remove_soldier
    from .funciones.start_simulation import start_simulation
else:
    from core.simulacion.simulation import Simulation
    from core.tropa.soldier_type import SoldierType
    from repository.scenario_repository import ScenarioRepository, scenario_repository
    from repository.simulation_repository import SimulationRepository, simulation_repository
    from service.elevated_graph.funciones.plan_towers import plan_towers
    from service.simulation.funciones.advance_simulation import advance_simulation
    from service.simulation.funciones.create_simulation import create_simulation
    from service.simulation.funciones.place_soldier import place_soldier
    from service.simulation.funciones.remove_soldier import remove_soldier
    from service.simulation.funciones.start_simulation import start_simulation


class SimulationService:
    """Facade for the confrontation use cases (logical clock, point 11).

    It contains no logic: each method takes the current scenario or
    simulation from its repository and delegates to a function in
    ``service/simulation/funciones``.
    """

    def __init__(self, scenarios: ScenarioRepository, simulations: SimulationRepository):
        """Create the service.

        Receives:
            scenarios: storage of the loaded scenario.
            simulations: storage of the current confrontation.
        Returns:
            None.
        """
        self._scenarios = scenarios
        self._simulations = simulations

    def create(self) -> Simulation:
        """Create (or restart) the confrontation from the loaded scenario.

        Receives: nothing.
        Returns:
            Simulation: new confrontation in SETUP.
        How it works:
            Reuses ``service/elevated_graph/funciones/plan_towers`` for the
            towers and ``create_simulation`` for the rest, then stores it.
        Raises:
            ScenarioNotLoadedError: if no scenario was loaded.
        """
        scenario = self._scenarios.get_current()
        simulation = create_simulation(scenario, plan_towers(scenario))
        self._simulations.save(simulation, scenario)
        return simulation

    def get(self) -> Simulation:
        """Return the confrontation of the loaded scenario.

        Receives: nothing.
        Returns:
            Simulation: current one.
        Raises:
            ScenarioNotLoadedError: if no scenario was loaded.
            SimulationNotCreatedError: if none was created for that scenario
                (for example, after loading another scenario).
        """
        return self._simulations.get_current(self._scenarios.get_current())

    def place_soldier(self, tower_id: str, soldier_type: SoldierType) -> Simulation:
        """Place a soldier in a tower (provisional, free, only before starting).

        Receives:
            tower_id: built tower.
            soldier_type: specialty.
        Returns:
            Simulation: updated confrontation.
        """
        return place_soldier(self.get(), tower_id, soldier_type)

    def remove_soldier(self, soldier_id: str) -> Simulation:
        """Remove a soldier before starting.

        Receives:
            soldier_id: soldier to remove.
        Returns:
            Simulation: updated confrontation.
        """
        return remove_soldier(self.get(), soldier_id)

    def start(self) -> Simulation:
        """Start the logical clock.

        Receives: nothing.
        Returns:
            Simulation: running confrontation.
        """
        return start_simulation(self.get())

    def advance(self, seconds: float) -> tuple:
        """Advance the logical clock.

        Receives:
            seconds: logical seconds to advance.
        Returns:
            tuple[Simulation, list[LogEntry]]: the confrontation and the log
            entries produced during the advance.
        """
        simulation = self.get()
        return simulation, advance_simulation(simulation, seconds)


simulation_service = SimulationService(scenario_repository, simulation_repository)
