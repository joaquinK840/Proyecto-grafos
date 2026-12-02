class SimulationStateError(ValueError):
    """Raised when an operation is not allowed in the current simulation state.

    Examples: placing soldiers after the start, advancing before starting
    or after the end.
    """


class TowerNotFoundError(LookupError):
    """Raised when a tower id is not one of the built towers."""


class SoldierNotFoundError(LookupError):
    """Raised when a soldier id is not in any tower."""
