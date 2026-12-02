from typing import Callable, Optional

if __package__.startswith("backend."):
    from ....core.arista.GE.edgeGE import EdgeGE
    from ....core.arista.GE.travel_mode import TravelMode
else:
    from core.arista.GE.edgeGE import EdgeGE
    from core.arista.GE.travel_mode import TravelMode


# Transport mode -> function that reads that mode's time from a GE edge.
# Adding a new mode only needs a new row here.
_WEIGHT_BY_MODE = {
    TravelMode.FOOT: EdgeGE.get_foot_time,
    TravelMode.MOTO: EdgeGE.get_moto_time,
}


def select_ge_weight(mode: TravelMode) -> Callable[[EdgeGE], Optional[float]]:
    """Return the weight function of a transport mode.

    Receives:
        mode: TravelMode.FOOT or TravelMode.MOTO.
    Returns:
        Callable: function edge -> time in seconds, or None when the edge
        does not allow that mode (so graph algorithms skip it).
    """
    return _WEIGHT_BY_MODE[mode]
