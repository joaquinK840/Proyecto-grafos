if __package__.startswith("backend."):
    from ....core.torre.planificacion.tower_plan import TowerPlan
    from ....domain.scenario import Scenario
else:
    from core.torre.planificacion.tower_plan import TowerPlan
    from domain.scenario import Scenario


def plan_towers(scenario: Scenario) -> TowerPlan:
    """Plan the towers of a scenario.

    Receives:
        scenario: loaded scenario (both graphs and the parameters).
    Returns:
        TowerPlan: towers chosen on GE to watch the GM corridors.
    How it works:
        Joins the data of the two graphs: asks GE to plan its towers over
        the GM corridors, with K = ``tower_limit`` and D0 =
        ``reference_time`` taken from the scenario parameters. The tree
        uses the foot time, as the project statement requires.
    """
    parameters = scenario.get_parameters()
    return scenario.get_ge().plan_towers(
        scenario.get_gm().get_edges(),
        tower_limit=parameters["tower_limit"],
        reference_time=parameters["reference_time"],
    )
