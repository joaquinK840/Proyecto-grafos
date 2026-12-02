from enum import Enum


class TravelMode(str, Enum):
    """Catalog of the ground transport modes that use GE edges.

    Values:
        FOOT: walking; uses ``EdgeGE.get_foot_time``.
        MOTO: motorcycle; uses ``EdgeGE.get_moto_time``.

    It inherits from ``str`` so it can be used directly as a query value
    ("foot" / "moto"). Helicopters are not listed: they fly between
    positions and do not use edges.
    """

    FOOT = "foot"
    MOTO = "moto"
