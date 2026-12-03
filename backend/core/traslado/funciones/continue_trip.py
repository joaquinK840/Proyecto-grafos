if __package__.startswith("backend."):
    from ..trip_step import TripStep
    from .find_ground_route import find_ground_route
else:
    from core.traslado.trip_step import TripStep
    from core.traslado.funciones.find_ground_route import find_ground_route


def continue_trip(trip, elevated, now: float) -> TripStep:
    """Decide how a transport goes on from the vertex where it stands.

    Receives:
        trip: Trip standing at an intermediate vertex (or stalled).
        elevated: GraphGE, for a new search when needed.
        now: current time (departure of the next edge).
    Returns:
        TripStep: CONTINUED, REROUTED or STALLED.
    How it works:
        Point 7: "when a bridge is destroyed, those that have not entered
        the affected edge recalculate the path from the next valid vertex;
        if there is no alternative they stay stopped at a vertex".
          1. If every pending edge is still available, it enters the next
             one (CONTINUED). The whole pending route is checked, so a
             bridge destroyed further ahead is avoided from this vertex
             instead of walking up to it. A trip created without any route
             (a crew that could not find a way back) has nothing pending,
             so it goes straight to the search.
          2. Otherwise it runs a new search from this vertex with the same
             mode; if a route exists it replaces the pending legs and
             enters the first edge (REROUTED).
          3. If no route exists the trip stays STALLED at this vertex; it
             is retried when connectivity changes (``retry_stalled_trips``).
        Complexity O(r) for the check of r pending edges, plus
        O((V + E) log V) when a new search is needed.
    """
    remaining = trip.get_remaining_edges()
    if remaining and all(edge.is_available() for edge in remaining):
        trip.start_leg(now)
        return TripStep.CONTINUED
    route = find_ground_route(elevated, trip.get_current_vertex().get_id(),
                              trip.get_destination().get_id(), trip.get_mode())
    if route is None:
        trip.stall()
        return TripStep.STALLED
    trip.replan(route)
    trip.start_leg(now)
    return TripStep.REROUTED
