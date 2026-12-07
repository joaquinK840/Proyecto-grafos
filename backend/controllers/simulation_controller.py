from fastapi import APIRouter, status

if __package__.startswith("backend."):
    from ..schemas.advance_schema import AdvanceRequest
    from ..schemas.build_tower_schema import BuildTowerRequest
    from ..schemas.flight_order_schema import FlightOrderRequest
    from ..schemas.recruit_soldier_schema import RecruitSoldierRequest
    from ..schemas.simulation_state_schema import SimulationStateResponse
    from ..schemas.transport_order_schema import TransportOrderRequest
    from ..service.simulation.simulation import simulation_service
else:
    from schemas.advance_schema import AdvanceRequest
    from schemas.build_tower_schema import BuildTowerRequest
    from schemas.flight_order_schema import FlightOrderRequest
    from schemas.recruit_soldier_schema import RecruitSoldierRequest
    from schemas.simulation_state_schema import SimulationStateResponse
    from schemas.transport_order_schema import TransportOrderRequest
    from service.simulation.simulation import simulation_service


router = APIRouter(prefix="/api/simulation", tags=["simulation"])


@router.post("", response_model=SimulationStateResponse, status_code=status.HTTP_201_CREATED)
def create_simulation():
    """Create (or restart) the confrontation from the loaded scenario.

    Receives: nothing.
    Returns:
        SimulationStateResponse: new confrontation in SETUP.
    """
    return SimulationStateResponse.from_entity(simulation_service.create())


@router.get("", response_model=SimulationStateResponse)
def get_simulation():
    """Return the current state of the confrontation.

    Receives: nothing.
    Returns:
        SimulationStateResponse: state (409 if none was created).
    """
    return SimulationStateResponse.from_entity(simulation_service.get())


@router.post("/towers", response_model=SimulationStateResponse)
def build_tower(payload: BuildTowerRequest):
    """Build a tower on a GE candidate chosen by the player.

    Receives:
        payload: ``vertex_id`` of the position (request body).
    Returns:
        SimulationStateResponse: updated state with the purchase in
        ``new_log`` (404 if the position does not exist; 409 if it is not a
        free candidate, the limit K was reached, the budget is not enough or
        the confrontation ended).
    """
    simulation, new_entries = simulation_service.build_tower(payload.vertex_id)
    return SimulationStateResponse.from_entity(simulation, new_entries)


@router.post("/soldiers", response_model=SimulationStateResponse)
def recruit_soldier(payload: RecruitSoldierRequest):
    """Buy a soldier with the budget; it appears at the base.

    Receives:
        payload: soldier type (request body).
    Returns:
        SimulationStateResponse: updated state with the purchase in
        ``new_log`` (409 if the budget is not enough or the confrontation
        ended).
    """
    simulation, new_entries = simulation_service.recruit(payload.soldier_type)
    return SimulationStateResponse.from_entity(simulation, new_entries)


@router.post("/engineers", response_model=SimulationStateResponse)
def recruit_engineer():
    """Buy an engineer with the budget; it appears at the base and joins the
    automatic repair queue of destroyed bridges.

    Receives: nothing.
    Returns:
        SimulationStateResponse: updated state with the purchase (and a crew
        dispatch, if a bridge was waiting) in ``new_log`` (409 if the budget
        is not enough or the confrontation ended).
    """
    simulation, new_entries = simulation_service.recruit_engineer()
    return SimulationStateResponse.from_entity(simulation, new_entries)


@router.post("/helicopters", response_model=SimulationStateResponse)
def recruit_helicopter():
    """Buy one helicopter from the configured fleet."""
    simulation, new_entries = simulation_service.recruit_helicopter()
    return SimulationStateResponse.from_entity(simulation, new_entries)


@router.post("/transports", response_model=SimulationStateResponse)
def order_transport(payload: TransportOrderRequest):
    """Order a ground transport of soldiers (point 7).

    Receives:
        payload: origin, destination, mode and soldiers (request body).
    Returns:
        SimulationStateResponse: updated state with the order in ``new_log``
        (409 with the reason if a check fails; the state is not modified
        then).
    """
    simulation, new_entries = simulation_service.order_transport(
        payload.origin_id, payload.destination_id, payload.mode, payload.soldier_ids,
    )
    return SimulationStateResponse.from_entity(simulation, new_entries)


@router.post("/flights", response_model=SimulationStateResponse)
def order_flight(payload: FlightOrderRequest):
    """Authorize a helicopter operation, including excess distribution."""
    simulation, new_entries = simulation_service.order_flight(
        payload.helicopter_id,
        payload.origin_id,
        payload.destination_id,
        payload.soldier_ids,
    )
    return SimulationStateResponse.from_entity(simulation, new_entries)


@router.post("/start", response_model=SimulationStateResponse)
def start_simulation():
    """Start the logical clock.

    Receives: nothing.
    Returns:
        SimulationStateResponse: running state.
    """
    return SimulationStateResponse.from_entity(simulation_service.start())


@router.post("/advance", response_model=SimulationStateResponse)
def advance_simulation(payload: AdvanceRequest):
    """Advance the logical clock some seconds.

    Receives:
        payload: logical seconds to advance (request body).
    Returns:
        SimulationStateResponse: state after the advance, with the log
        entries produced in ``new_log``.
    """
    simulation, new_entries = simulation_service.advance(payload.seconds)
    return SimulationStateResponse.from_entity(simulation, new_entries)
