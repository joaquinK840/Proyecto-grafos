def collect_soldiers_at(find_soldier, soldier_ids: list, origin_id: str, error_type) -> list:
    """Return the requested soldiers, checking they can leave from a position.

    Receives:
        find_soldier: function id -> Soldier or None (the soldier registry).
        soldier_ids: soldiers requested.
        origin_id: position they must be at.
        error_type: exception class of the caller (ground or air rejection).
    Returns:
        list[Soldier]: the soldiers, in request order.
    How it works:
        Shared by the ground transport and the flights ("disponibilidad de
        los soldados" / "soldados presentes en recogida"): each soldier must
        exist, be available (not travelling nor booked by a flight) and
        stand at the origin. O(n).
    Raises:
        error_type: with the first failed check.
    """
    soldiers = []
    for soldier_id in soldier_ids:
        soldier = find_soldier(soldier_id)
        if soldier is None:
            raise error_type(f"soldier {soldier_id} does not exist")
        if not soldier.is_available():
            raise error_type(f"soldier {soldier_id} is already assigned to another operation")
        if soldier.get_location_id() != origin_id:
            raise error_type(
                f"soldier {soldier_id} is at {soldier.get_location_id()}, not at {origin_id}"
            )
        soldiers.append(soldier)
    return soldiers
