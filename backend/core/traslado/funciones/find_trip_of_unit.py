def find_trip_of_unit(trips, unit_id: str):
    """Return the ground trip a unit is travelling in.

    Receives:
        trips: iterable of active Trip (the trips registry).
        unit_id: soldier or engineer to look for.
    Returns:
        Optional[Trip]: its trip, or None when it is not travelling by ground.
    How it works:
        Linear search over the active trips and their units, O(t · u); there
        are only a few trips at a time.
    """
    return next((trip for trip in trips
                 if any(unit.get_id() == unit_id for unit in trip.get_units())), None)
