from enum import Enum


class SoldierType(Enum):
    """Catalog of the defensive unit specialties (point 5).

    Values:
        INFANTRY: cheap, short range, attacks often.
        SNIPER: long range, strong single shots.
        ARTILLERY: area damage to every enemy in range.
    """

    INFANTRY = "infantry"
    SNIPER = "sniper"
    ARTILLERY = "artillery"
