class TransportRejectedError(ValueError):
    """Raised when a transport request fails one of its checks (point 7).

    The message says which check failed (origin, destination, route,
    soldiers or tower capacity). It is raised before any change, so a
    rejected request never modifies the state.
    """
