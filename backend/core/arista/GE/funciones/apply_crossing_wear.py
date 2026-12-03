if __package__.startswith("backend."):
    from ..travel_mode import TravelMode
else:
    from core.arista.GE.travel_mode import TravelMode


def apply_crossing_wear(edge, mode: TravelMode) -> bool:
    """Wear a bridge down after a finished crossing (point 8).

    Receives:
        edge: EdgeGE whose crossing has just finished.
        mode: TravelMode of the crossing.
    Returns:
        bool: True only when THIS crossing destroyed the bridge.
    How it works:
        Point 8: "cada motocicleta que termine de cruzar un puente reducirá
        en uno su resistencia actual, con independencia de los ocupantes. El
        desplazamiento a pie no lo desgasta". So only a motorcycle on a
        bridge that is still standing loses one point (``EdgeGE.wear_down``).
        A crossing that started before the bridge fell may still finish
        ("los cruces iniciados previamente podrán terminar"); it finds the
        bridge already at zero and does not wear it again. Paths never wear.
        O(1).
    """
    if mode is not TravelMode.MOTO or not edge.is_bridge() or edge.is_destroyed():
        return False
    edge.wear_down()
    return edge.is_destroyed()
