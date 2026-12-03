class SimulationStateError(ValueError):
    """Raised when an operation is not allowed in the current simulation state.

    Examples: advancing before starting, starting twice, or buying soldiers
    and ordering transports after the end.
    """
