from enum import Enum


class EnemyType(Enum):
    """Catalog of the convoy machines (point 6).

    Values:
        TANK: the toughest machine.
        TRUCK: medium machine.
        ROBOT: robot soldier, the weakest machine.
    """

    TANK = "tank"
    TRUCK = "truck"
    ROBOT = "robot"
