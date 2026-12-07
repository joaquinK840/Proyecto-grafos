if __package__.startswith("backend."):
    from ...grafo.GE.funciones.validate_endpoints import validate_endpoints
    from ...helicoptero.helicopter_status import HelicopterStatus
    from ...torre.funciones.require_built_tower import require_built_tower
    from ...traslado.funciones.validate_group_size import validate_group_size
    from ...tropa.funciones.collect_soldiers_at import collect_soldiers_at
    from ..flight_capacity import FLIGHT_CAPACITY
    from ..flight_errors import FlightRejectedError
    from ..flight_plan import FlightPlan
    from .count_departures import count_departures
    from .plan_flight_distribution import plan_flight_distribution
else:
    from core.grafo.GE.funciones.validate_endpoints import validate_endpoints
    from core.helicoptero.helicopter_status import HelicopterStatus
    from core.torre.funciones.require_built_tower import require_built_tower
    from core.traslado.funciones.validate_group_size import validate_group_size
    from core.tropa.funciones.collect_soldiers_at import collect_soldiers_at
    from core.vuelo.flight_capacity import FLIGHT_CAPACITY
    from core.vuelo.flight_errors import FlightRejectedError
    from core.vuelo.flight_plan import FlightPlan
    from core.vuelo.funciones.count_departures import count_departures
    from core.vuelo.funciones.plan_flight_distribution import plan_flight_distribution


def validate_flight_request(elevated, towers: list, find_tower, find_soldier, find_helicopter,
                            budget, helicopter_id: str, origin_id: str, destination_id: str,
                            soldier_ids: list) -> FlightPlan:
    """Check a helicopter request and plan its distribution (point 9).

    Receives:
        elevated: GraphGE of the confrontation.
        towers: built Tower list (candidates for the surplus).
        find_tower: function id -> built Tower or None.
        find_soldier: function id -> Soldier or None.
        find_helicopter: function id -> Helicopter or None.
        budget: Budget that pays the operation.
        helicopter_id: aircraft requested.
        origin_id: pickup position.
        destination_id: tower chosen for the soldiers.
        soldier_ids: soldiers to carry.
    Returns:
        FlightPlan: validated data and the planned tower for each passenger.
    How it works:
        Every check runs before anything changes ("la autorización requiere
        verificar helicóptero disponible, presupuesto, soldados presentes en
        recogida y posiciones válidas"):
          1. 1 to 4 soldiers, no repetitions (shared ``validate_group_size``);
          2. positions exist and differ (shared ``validate_endpoints``);
          3. the helicopter exists and is available;
          4. the destination is a built tower (shared ``require_built_tower``);
          5. soldiers exist, are available and at the pickup (shared
             ``collect_soldiers_at``);
          6. the budget covers the operation (``Budget.describe_shortfall``
             gives the message);
          7. ``plan_flight_distribution`` assigns every passenger to the
             destination or, with its surplus, to the nearest towers with
             free places (counting the places the pickup itself opens).
    Raises:
        FlightRejectedError: with the reason of the first failed check.
    """
    validate_group_size(soldier_ids, FLIGHT_CAPACITY, "a flight", FlightRejectedError)
    validate_endpoints(elevated, origin_id, destination_id, FlightRejectedError)

    helicopter = find_helicopter(helicopter_id)
    if helicopter is None:
        raise FlightRejectedError(f"helicopter {helicopter_id} does not exist")
    if helicopter.get_status() is not HelicopterStatus.AVAILABLE:
        raise FlightRejectedError(f"helicopter {helicopter_id} is not available")

    destination = require_built_tower(find_tower, destination_id, FlightRejectedError)

    soldiers = collect_soldiers_at(find_soldier, soldier_ids, origin_id, FlightRejectedError)
    if not budget.can_afford(helicopter.get_flight_cost()):
        raise FlightRejectedError(budget.describe_shortfall(helicopter.get_flight_cost()))

    assignments, unassigned = plan_flight_distribution(
        destination.get_vertex(), towers, soldier_ids, count_departures(soldiers),
    )
    return FlightPlan(
        helicopter=helicopter,
        origin=elevated.get_vertex(origin_id),
        destination=destination.get_vertex(),
        soldiers=tuple(soldiers),
        tower_assignments=assignments,
        unassigned_soldier_ids=unassigned,
    )
