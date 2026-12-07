if __package__.startswith("backend."):
    from ...tropa.soldier import Soldier
    from ...tropa.soldier_type import SoldierType
    from ..log_kind import LogKind
    from .purchase_unit import purchase_unit
else:
    from core.tropa.soldier import Soldier
    from core.tropa.soldier_type import SoldierType
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.purchase_unit import purchase_unit


def recruit_soldier(simulation, soldier_type: SoldierType):
    """Buy a soldier; it appears at the base (points 7 and 10).

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        soldier_type: specialty to buy.
    Returns:
        Soldier: the new soldier, AT_BASE, with id ``<type>-NN``.
    How it works:
        Takes the scenario price of the specialty
        (``SoldierPurchaseCosts.for_type``, which also validates the type)
        and delegates the payment, creation and log to ``purchase_unit``.
    Raises:
        TypeError: if the type is not a SoldierType.
        SimulationStateError / InsufficientBudgetError: see ``purchase_unit``.
    """
    cost = simulation.get_soldier_costs().for_type(soldier_type)
    return purchase_unit(
        simulation, cost,
        lambda base: Soldier(simulation.get_ids().next(soldier_type.value), soldier_type,
                             base.get_id()),
        simulation.get_soldiers().add, LogKind.SOLDIER_RECRUITED,
        lambda soldier: {"soldier_id": soldier.get_id(), "soldier_type": soldier_type.value},
    )
