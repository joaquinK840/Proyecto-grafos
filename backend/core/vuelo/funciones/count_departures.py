def count_departures(soldiers: list) -> dict:
    """Count how many passengers leave each tower.

    Receives:
        soldiers: Soldier list of a flight.
    Returns:
        dict[str, int]: {tower_id: soldiers it loses at the pickup}; soldiers
        that are not in a tower are not counted.
    How it works:
        Those places open when the helicopter collects the group, so the
        distribution plan can already reserve them for this same flight.
        O(n).
    """
    departures = {}
    for soldier in soldiers:
        tower_id = soldier.get_tower_id()
        if tower_id is not None:
            departures[tower_id] = departures.get(tower_id, 0) + 1
    return departures
