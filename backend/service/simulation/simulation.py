from typing import Optional

if __package__.startswith("backend."):
    from ...core.arista.GE.travel_mode import TravelMode
    from ...core.simulacion.simulation import Simulation
    from ...core.tropa.soldier_type import SoldierType
    from ...repository.scenario_repository import ScenarioRepository, scenario_repository
    from ...repository.simulation_repository import SimulationRepository, simulation_repository
    from ..elevated_graph.elevated_graph import ElevatedGraphService
    from .funciones.advance_simulation import advance_simulation
    from .funciones.build_tower import build_tower
    from .funciones.create_and_store_simulation import create_and_store_simulation
    from .funciones.order_flight import order_flight
    from .funciones.order_transport import order_transport
    from .funciones.recruit_engineer import recruit_engineer
    from .funciones.recruit_helicopter import recruit_helicopter
    from .funciones.recruit_soldier import recruit_soldier
    from .funciones.start_simulation import start_simulation
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.simulacion.simulation import Simulation
    from core.tropa.soldier_type import SoldierType
    from repository.scenario_repository import ScenarioRepository, scenario_repository
    from repository.simulation_repository import SimulationRepository, simulation_repository
    from service.elevated_graph.elevated_graph import ElevatedGraphService
    from service.simulation.funciones.advance_simulation import advance_simulation
    from service.simulation.funciones.build_tower import build_tower
    from service.simulation.funciones.create_and_store_simulation import create_and_store_simulation
    from service.simulation.funciones.order_flight import order_flight
    from service.simulation.funciones.order_transport import order_transport
    from service.simulation.funciones.recruit_engineer import recruit_engineer
    from service.simulation.funciones.recruit_helicopter import recruit_helicopter
    from service.simulation.funciones.recruit_soldier import recruit_soldier
    from service.simulation.funciones.start_simulation import start_simulation


class SimulationService:
    """Facade for the confrontation use cases (logical clock, point 11).

    It contains no logic: each method takes the current scenario or
    simulation from its repository and delegates to a function in
    ``service/simulation/funciones``. The towers are planned through the GE
    facade, which is injected (it never imports another service's
    functions).
    """

    def __init__(self, scenarios: ScenarioRepository, simulations: SimulationRepository,
                 elevated_graphs: Optional[ElevatedGraphService] = None):
        """Create the service.

        Receives:
            scenarios: storage of the loaded scenario.
            simulations: storage of the current confrontation.
            elevated_graphs: GE facade used to plan the towers; by default a
                new one over the same scenario storage.
        Returns:
            None.
        """
        self._scenarios = scenarios
        self._simulations = simulations
        self._elevated_graphs = elevated_graphs or ElevatedGraphService(scenarios)

    def create(self) -> Simulation:
        """Create (or restart) the confrontation from the loaded scenario.

        Receives: nothing.
        Returns:
            Simulation: new confrontation in SETUP.
        How it works:
            Delegates to ``create_and_store_simulation`` with the GE facade
            as tower planner.
        Raises:
            ScenarioNotLoadedError: if no scenario was loaded.
        """
        return create_and_store_simulation(self._scenarios.get_current(),
                                           self._elevated_graphs.plan_towers, self._simulations)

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

    def recruit(self, soldier_type: SoldierType) -> tuple:
        """Buy a soldier, who appears at the base.

        Receives:
            soldier_type: specialty to buy.
        Returns:
            tuple[Simulation, list[LogEntry]]: updated confrontation and the
            entries produced by the purchase.
        """
        return recruit_soldier(self.get(), soldier_type)

    def build_tower(self, vertex_id: str) -> tuple:
        """Build a tower on a GE candidate chosen by the player.

        Receives:
            vertex_id: position of the tower.
        Returns:
            tuple[Simulation, list[LogEntry]]: updated confrontation and the
            entries produced (the purchase).
        """
        return build_tower(self.get(), vertex_id)

    def recruit_engineer(self) -> tuple:
        """Buy an engineer, who appears at the base.

        Receives: nothing.
        Returns:
            tuple[Simulation, list[LogEntry]]: updated confrontation and the
            entries produced (the purchase and, maybe, a crew dispatch).
        """
        return recruit_engineer(self.get())

    def recruit_helicopter(self) -> tuple:
        """Buy a helicopter, which appears at the base.

        Receives: nothing.
        Returns:
            tuple[Simulation, list[LogEntry]]: updated confrontation and the
            entries produced by the purchase.
        """
        return recruit_helicopter(self.get())

    def order_transport(self, origin_id: str, destination_id: str, mode: TravelMode,
                        soldier_ids: list) -> tuple:
        """Send soldiers by ground between two GE positions.

        Receives:
            origin_id: position where the soldiers are.
            destination_id: position where they go.
            mode: FOOT or MOTO.
            soldier_ids: soldiers to move.
        Returns:
            tuple[Simulation, list[LogEntry]]: updated confrontation and the
            entries produced by the order.
        """
        return order_transport(self.get(), origin_id, destination_id, mode, soldier_ids)

    def order_flight(self, helicopter_id: str, origin_id: str, destination_id: str,
                     soldier_ids: list) -> tuple:
        """Authorize a helicopter operation.

        Receives:
            helicopter_id: aircraft to use.
            origin_id: pickup position.
            destination_id: tower chosen for the soldiers.
            soldier_ids: soldiers to carry.
        Returns:
            tuple[Simulation, list[LogEntry]]: updated confrontation and the
            entries produced by the authorization.
        """
        return order_flight(self.get(), helicopter_id, origin_id, destination_id, soldier_ids)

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
        return advance_simulation(self.get(), seconds)


simulation_service = SimulationService(scenario_repository, simulation_repository)
