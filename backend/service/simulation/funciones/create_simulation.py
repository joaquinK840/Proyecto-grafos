if __package__.startswith("backend."):
    from ....core.helicoptero.helicopter_settings import HelicopterSettings
    from ....core.oleada.wave_rules import WaveRules
    from ....core.presupuesto.budget import Budget
    from ....core.reparacion.repair_settings import RepairSettings
    from ....core.simulacion.simulation import Simulation
    from ....core.torre.planificacion.tower_plan import TowerPlan
    from ....core.torre.tower_settings import TowerSettings
    from ....core.tropa.soldier_purchase_costs import SoldierPurchaseCosts
    from ....domain.scenario import Scenario
else:
    from core.helicoptero.helicopter_settings import HelicopterSettings
    from core.oleada.wave_rules import WaveRules
    from core.presupuesto.budget import Budget
    from core.reparacion.repair_settings import RepairSettings
    from core.simulacion.simulation import Simulation
    from core.torre.planificacion.tower_plan import TowerPlan
    from core.torre.tower_settings import TowerSettings
    from core.tropa.soldier_purchase_costs import SoldierPurchaseCosts
    from domain.scenario import Scenario


def create_simulation(scenario: Scenario, plan: TowerPlan, elevated) -> Simulation:
    """Build a new confrontation from the loaded scenario.

    Receives:
        scenario: loaded scenario (graphs and parameters).
        plan: tower plan made on ``elevated``; only a suggestion, because
            the player builds the towers.
        elevated: the confrontation's own copy of GE (``Graph.clone``), so
            bridges worn down or rebuilt during the game never change the
            loaded scenario.
    Returns:
        Simulation: confrontation in SETUP state, clock at 0, no towers and
        wave 1 at the maze entry.
    How it works:
        Turns the parameters into the core rules of the game:
        - Towers: ``TowerSettings`` (``tower_cost``, K = ``tower_limit``)
          and the plan's positions as suggestions.
        - Waves: ``WaveRules`` from the ``wave_*`` parameters.
        - Budget: ``initial_budget``.
        - Repairs: ``bridge_rebuild_time``, ``bridge_rebuild_people`` (crew
          size N) and ``engineer_cost``.
        - Helicopters: count, speed, purchase cost, flight cost and uses.
        - Soldiers: purchase cost of each specialty.
        - Coefficients: α (danger_alpha), β (height_beta),
          combat_interval and time_limit.
    """
    parameters = scenario.get_parameters()
    return Simulation(
        maze=scenario.get_gm(),
        elevated=elevated,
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
        helicopter_settings=HelicopterSettings(
            max_count=parameters["helicopter_count"],
            speed=parameters["helicopter_speed"],
            purchase_cost=parameters["helicopter_purchase_cost"],
            flight_cost=parameters["helicopter_cost"],
            max_uses=parameters["helicopter_max_uses"],
        ),
        soldier_costs=SoldierPurchaseCosts(
            infantry=parameters["infantry_cost"],
            sniper=parameters["sniper_cost"],
            artillery=parameters["artillery_cost"],
        ),
        tower_settings=TowerSettings(cost=parameters["tower_cost"], limit=parameters["tower_limit"]),
        wave_rules=WaveRules(
            initial_robots=parameters["wave_initial_robots"],
            robots_per_wave=parameters["wave_robot_increment"],
            truck_every=parameters["wave_truck_every"],
            trucks_per_step=parameters["wave_truck_count"],
            tank_every=parameters["wave_tank_every"],
            tanks_per_step=parameters["wave_tank_count"],
        ),
        suggested_tower_ids=plan.get_tower_ids(),
    )