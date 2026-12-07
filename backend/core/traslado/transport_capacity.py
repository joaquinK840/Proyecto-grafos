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
