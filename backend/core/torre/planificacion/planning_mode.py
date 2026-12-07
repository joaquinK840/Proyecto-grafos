if __package__.startswith("backend."):
    from ...arista.GE.travel_mode import TravelMode
else:
    from core.arista.GE.travel_mode import TravelMode


# Transport mode whose time weights the spanning tree T_E of the tower
# planning (point 4: "tiempo a pie"). Single source for the core (GraphGE)
# and for the API response of the plan.
PLANNING_MODE = TravelMode.FOOT