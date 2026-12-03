if __package__.startswith("backend."):
    from ..flight_errors import FlightRejectedError
    from ..flight_plan import FlightPlan
    from ...helicoptero.helicopter_status import HelicopterStatus
    from .plan_flight_distribution import plan_flight_distribution
else:
    from core.vuelo.flight_errors import FlightRejectedError
    from core.vuelo.flight_plan import FlightPlan
    from core.helicoptero.helicopter_status import HelicopterStatus
    from core.vuelo.funciones.plan_flight_distribution import plan_flight_distribution


def validate_flight_request(simulation, helicopter_id: str, origin_id: str,
                            destination_id: str, soldier_ids: list) -> FlightPlan:
    """Validate all flight conditions and plan reservations before mutation."""
    if not 1 <= len(soldier_ids) <= 4:
        raise FlightRejectedError(
            f"a flight carries between 1 and 4 soldiers, {len(soldier_ids)} requested"
        )
    if len(set(soldier_ids)) != len(soldier_ids):
        raise FlightRejectedError("a soldier is repeated in the flight request")

    elevated = simulation.get_elevated()
    for vertex_id, role in ((origin_id, "origin"), (destination_id, "destination")):
        if not elevated.has_vertex(vertex_id):
            raise FlightRejectedError(f"{role} {vertex_id} does not exist in GE")
    if origin_id == destination_id:
        raise FlightRejectedError("origin and destination must be different")

    helicopter = simulation.find_helicopter(helicopter_id)
    if helicopter is None:
        raise FlightRejectedError(f"helicopter {helicopter_id} does not exist")
    if helicopter.get_status() is not HelicopterStatus.AVAILABLE:
        raise FlightRejectedError(f"helicopter {helicopter_id} is not available")

    destination = simulation.find_tower(destination_id)
    if destination is None:
        raise FlightRejectedError(f"destination {destination_id} is not a built tower")

    soldiers = []
    for soldier_id in soldier_ids:
        soldier = simulation.find_soldier(soldier_id)
        if soldier is None:
            raise FlightRejectedError(f"soldier {soldier_id} does not exist")
        if not soldier.is_available():
            raise FlightRejectedError(f"soldier {soldier_id} is already assigned to transport")
        if soldier.get_location_id() != origin_id:
            raise FlightRejectedError(
                f"soldier {soldier_id} is at {soldier.get_location_id()}, not at {origin_id}"
            )
        soldiers.append(soldier)

    if not simulation.get_budget().can_afford(helicopter.get_cost()):
        raise FlightRejectedError(
            f"insufficient budget: {helicopter.get_cost()} needed, "
            f"{simulation.get_budget().get_available()} available"
        )

    departures = {}
    for soldier in soldiers:
        tower_id = soldier.get_tower_id()
        if tower_id is not None:
            departures[tower_id] = departures.get(tower_id, 0) + 1
    assignments, unassigned = plan_flight_distribution(
        destination.get_vertex(), simulation.get_towers(), soldier_ids, departures,
    )
    return FlightPlan(
        helicopter=helicopter,
        origin=elevated.get_vertex(origin_id),
        destination=destination.get_vertex(),
        soldiers=tuple(soldiers),
        tower_assignments=assignments,
        unassigned_soldier_ids=unassigned,
    )
