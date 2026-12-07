if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from ....repository.simulation_repository import SimulationRepository
    from .create_simulation import create_simulation
else:
    from core.simulacion.simulation import Simulation
    from repository.simulation_repository import SimulationRepository
    from service.simulation.funciones.create_simulation import create_simulation


def create_and_store_simulation(scenario, plan_towers, simulations: SimulationRepository) -> Simulation:
    """Build a new confrontation for a scenario and keep it.

    Receives:
        scenario: loaded Scenario.
        plan_towers: function GraphGE -> TowerPlan (the GE facade operation).
        simulations: storage of the current confrontation.
    Returns:
        Simulation: new confrontation in SETUP.
    How it works:
        Gives the confrontation its own copy of GE (bridges change during
        the game, the loaded scenario must not), plans the suggested towers
        on that copy, builds the rest with
        ``create_simulation`` and stores it next to its scenario.
    """
    elevated = scenario.get_ge().clone()
    simulation = create_simulation(scenario, plan_towers(elevated), elevated)
    simulations.save(simulation, scenario)
    return simulation
