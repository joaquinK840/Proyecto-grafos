if __package__.startswith("backend."):
    from ....core.convoy.convoy import Convoy
    from ....core.convoy.funciones.build_convoy_units import build_convoy_units
    from ....core.simulacion.simulation import Simulation
    from ....core.torre.funciones.build_towers import build_towers
    from ....core.torre.planificacion.tower_plan import TowerPlan
    from ....domain.scenario import Scenario
    from ....domain.scenario_errors import ScenarioValidationError
else:
    from core.convoy.convoy import Convoy
    from core.convoy.funciones.build_convoy_units import build_convoy_units
    from core.simulacion.simulation import Simulation
    from core.torre.funciones.build_towers import build_towers
    from core.torre.planificacion.tower_plan import TowerPlan
    from domain.scenario import Scenario
    from domain.scenario_errors import ScenarioValidationError


def create_simulation(scenario: Scenario, plan: TowerPlan) -> Simulation:
    """Build a new confrontation from the loaded scenario.

    Receives:
        scenario: loaded scenario (graphs, parameters and convoy amounts).
        plan: tower plan of that scenario (the towers never move).
    Returns:
        Simulation: confrontation in SETUP state, clock at 0.
    How it works:
        - Towers: ``build_towers(plan)``, empty.
        - Convoy: ``build_convoy_units`` from the JSON amounts, placed at
          the maze entry.
        - Coefficients from the parameters: α (danger_alpha), β
          (height_beta), combat_interval and time_limit.
    Raises:
        ScenarioValidationError: if the scenario has no enemy machines.
    """
    parameters = scenario.get_parameters()
    gm = scenario.get_gm()
    try:
        units = build_convoy_units(scenario.get_convoy())
    except ValueError as error:
        raise ScenarioValidationError(f"convoy: {error}") from error
    return Simulation(
        maze=gm,
        towers=build_towers(plan),
        convoy=Convoy(units, gm.get_entry()),
        alpha=parameters["danger_alpha"],
        beta=parameters["height_beta"],
        combat_interval=parameters["combat_interval"],
        time_limit=parameters["time_limit"],
    )
