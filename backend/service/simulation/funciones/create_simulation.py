if __package__.startswith("backend."):
    from ....core.convoy.convoy import Convoy
    from ....core.convoy.funciones.build_convoy_units import build_convoy_units
    from ....core.presupuesto.budget import Budget
    from ....core.helicoptero.helicopter import Helicopter
    from ....core.reparacion.repair_settings import RepairSettings
    from ....core.simulacion.simulation import Simulation
    from ....core.torre.funciones.build_towers import build_towers
    from ....core.torre.planificacion.tower_plan import TowerPlan
    from ....domain.scenario import Scenario
    from ....domain.scenario_errors import ScenarioValidationError
else:
    from core.convoy.convoy import Convoy
    from core.convoy.funciones.build_convoy_units import build_convoy_units
    from core.presupuesto.budget import Budget
    from core.helicoptero.helicopter import Helicopter
    from core.reparacion.repair_settings import RepairSettings
    from core.simulacion.simulation import Simulation
    from core.torre.funciones.build_towers import build_towers
    from core.torre.planificacion.tower_plan import TowerPlan
    from domain.scenario import Scenario
    from domain.scenario_errors import ScenarioValidationError


def create_simulation(scenario: Scenario, plan: TowerPlan, elevated) -> Simulation:
    """Build a new confrontation from the loaded scenario.

    Receives:
        scenario: loaded scenario (graphs, parameters and convoy amounts).
        plan: tower plan made on ``elevated`` (the towers never move).
        elevated: the confrontation's own copy of GE (``Graph.clone``), so
            bridges worn down or rebuilt during the game never change the
            loaded scenario.
    Returns:
        Simulation: confrontation in SETUP state, clock at 0.
    How it works:
        - Towers: ``build_towers(plan)``, empty.
        - GE: the soldiers and engineers are bought at its base and move
          over it.
        - Convoy: ``build_convoy_units`` from the JSON amounts, placed at
          the maze entry.
        - Budget: ``initial_budget`` of the parameters.
        - Repairs: ``bridge_rebuild_time``, ``bridge_rebuild_people`` (crew
          size N) and ``engineer_cost``.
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
        elevated=elevated,
        towers=build_towers(plan),
        convoy=Convoy(units, gm.get_entry()),
        budget=Budget(parameters["initial_budget"]),
        alpha=parameters["danger_alpha"],
        beta=parameters["height_beta"],
        combat_interval=parameters["combat_interval"],
        time_limit=parameters["time_limit"],
        repairs=RepairSettings(
            rebuild_time=parameters["bridge_rebuild_time"],
            crew_size=parameters["bridge_rebuild_people"],
            engineer_cost=parameters["engineer_cost"],
        ),
        helicopters=[
            Helicopter(
                f"helicopter-{number:02d}",
                elevated.get_base(),
                parameters["helicopter_speed"],
                parameters["helicopter_cost"],
                parameters["helicopter_max_uses"],
            )
            for number in range(1, parameters["helicopter_count"] + 1)
        ],
    )
