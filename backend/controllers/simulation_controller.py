from fastapi import APIRouter, status

if __package__.startswith("backend."):
    from ..schemas.advance_schema import AdvanceRequest
    from ..schemas.place_soldier_schema import PlaceSoldierRequest
    from ..schemas.simulation_state_schema import SimulationStateResponse
    from ..service.simulation.simulation import simulation_service
else:
    from schemas.advance_schema import AdvanceRequest
    from schemas.place_soldier_schema import PlaceSoldierRequest
    from schemas.simulation_state_schema import SimulationStateResponse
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


@router.post("/soldiers", response_model=SimulationStateResponse)
def place_soldier(payload: PlaceSoldierRequest):
    """Place a soldier in a tower before starting (provisional, free).

    Receives:
        payload: tower id and soldier type (request body).
    Returns:
        SimulationStateResponse: updated state.
    """
    simulation = simulation_service.place_soldier(payload.tower_id, payload.soldier_type)
    return SimulationStateResponse.from_entity(simulation)


@router.delete("/soldiers/{soldier_id}", response_model=SimulationStateResponse)
def remove_soldier(soldier_id: str):
    """Remove a soldier before starting.

    Receives:
        soldier_id: soldier to remove (URL path).
    Returns:
        SimulationStateResponse: updated state.
    """
    return SimulationStateResponse.from_entity(simulation_service.remove_soldier(soldier_id))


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
