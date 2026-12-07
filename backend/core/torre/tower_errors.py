class TowerCapacityError(ValueError):
    """Raised when a tower has no free place (``Tower.free_capacity()`` is 0)."""


class SoldierNotInTowerError(LookupError):
    """Raised when a soldier is expected in a tower (or its reservations) and is not there."""


class TowerPlacementError(ValueError):
    """Raised when a tower cannot be built on a position (not a candidate, already built or limit K reached)."""
