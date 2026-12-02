class TowerCapacityError(ValueError):
    """Raised when a tower has no free place (occupants + reservations = 3)."""


class SoldierNotInTowerError(LookupError):
    """Raised when a soldier is expected in a tower (or its reservations) and is not there."""
