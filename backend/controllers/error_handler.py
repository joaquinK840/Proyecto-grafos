from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

if __package__.startswith("backend."):
    from ..core.grafo.grafoCommon.graph_errors import (DuplicateEdgeError, DuplicateVertexError,
                                                   GraphValidationError, VertexNotFoundError)
    from ..core.helicoptero.helicopter_errors import HelicopterLimitError
    from ..core.presupuesto.budget_errors import InsufficientBudgetError
    from ..core.simulacion.simulation_errors import SimulationStateError
    from ..core.torre.tower_errors import (SoldierNotInTowerError, TowerCapacityError,
                                          TowerPlacementError)
    from ..core.traslado.transport_errors import TransportRejectedError
    from ..core.vuelo.flight_errors import FlightRejectedError
    from ..domain.scenario_errors import ScenarioNotLoadedError, ScenarioValidationError
    from ..domain.simulation_errors import SimulationNotCreatedError
else:
    from core.grafo.grafoCommon.graph_errors import (DuplicateEdgeError, DuplicateVertexError,
                                                GraphValidationError, VertexNotFoundError)
    from core.helicoptero.helicopter_errors import HelicopterLimitError
    from core.presupuesto.budget_errors import InsufficientBudgetError
    from core.simulacion.simulation_errors import SimulationStateError
    from core.torre.tower_errors import (SoldierNotInTowerError, TowerCapacityError,
                                       TowerPlacementError)
    from core.traslado.transport_errors import TransportRejectedError
    from core.vuelo.flight_errors import FlightRejectedError
    from domain.scenario_errors import ScenarioNotLoadedError, ScenarioValidationError
    from domain.simulation_errors import SimulationNotCreatedError


# Domain exception -> HTTP status code. Adding a new error only needs a row.
_STATUS_BY_ERROR = {
    VertexNotFoundError: status.HTTP_404_NOT_FOUND,
    GraphValidationError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    DuplicateVertexError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    DuplicateEdgeError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    SoldierNotInTowerError: status.HTTP_409_CONFLICT,
    ScenarioValidationError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    ScenarioNotLoadedError: status.HTTP_409_CONFLICT,
    SimulationNotCreatedError: status.HTTP_409_CONFLICT,
    SimulationStateError: status.HTTP_409_CONFLICT,
    TowerCapacityError: status.HTTP_409_CONFLICT,
    TowerPlacementError: status.HTTP_409_CONFLICT,
    InsufficientBudgetError: status.HTTP_409_CONFLICT,
    HelicopterLimitError: status.HTTP_409_CONFLICT,
    TransportRejectedError: status.HTTP_409_CONFLICT,
    FlightRejectedError: status.HTTP_409_CONFLICT,
}


def _build_handler(status_code: int):
    """Create an exception handler that answers with a fixed status code.

    Receives:
        status_code: HTTP status to return.
    Returns:
        Callable: async FastAPI handler that responds {"detail": message}.
    """

    async def handler(request: Request, exception: Exception) -> JSONResponse:
        """Turn a domain exception into a JSON HTTP response.

        Receives:
            request: current request (unused).
            exception: the raised domain exception.
        Returns:
            JSONResponse: {"detail": str(exception)} with ``status_code``.
        """
        return JSONResponse(status_code=status_code, content={"detail": str(exception)})

    return handler


def register_exception_handlers(app: FastAPI) -> None:
    """Register every domain exception handler in the app.

    Receives:
        app: FastAPI application.
    Returns:
        None.
    """
    for error_type, status_code in _STATUS_BY_ERROR.items():
        app.add_exception_handler(error_type, _build_handler(status_code))
