if __package__.startswith("backend."):
    from ..arista.GE.travel_mode import TravelMode
else:
    from core.arista.GE.travel_mode import TravelMode


# Maximum soldiers moved by one ground operation (point 7): on foot one
# soldier per operation, by motorcycle one or two together. A new mode is a
# new row.
TRANSPORT_CAPACITY = {
    TravelMode.FOOT: 1,
    TravelMode.MOTO: 2,
}


def get_transport_capacity(mode: TravelMode) -> int:
    """Return how many soldiers one operation of a mode can move.

    Receives:
        mode: TravelMode of the operation.
    Returns:
        int: 1 on foot, 2 by motorcycle.
    Raises:
        TypeError: if the mode is not a TravelMode.
    """
    if not isinstance(mode, TravelMode):
        raise TypeError("mode must be a TravelMode")
    return TRANSPORT_CAPACITY[mode]
