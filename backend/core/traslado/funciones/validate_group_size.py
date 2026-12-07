def validate_group_size(soldier_ids: list, capacity: int, label: str, error_type) -> None:
    """Check how many soldiers an operation moves.

    Receives:
        soldier_ids: soldiers requested.
        capacity: maximum of the vehicle (1 on foot, 2 by motorcycle, 4 by
            helicopter).
        label: name of the operation for the message ("foot", "a flight"...).
        error_type: exception class of the caller (ground or air rejection).
    Returns:
        None.
    How it works:
        Shared by the ground transport (point 7) and the flights (point 9):
        between 1 and ``capacity`` soldiers and none repeated. O(n).
    Raises:
        error_type: if the group is empty, too big or has repetitions.
    """
    if not 1 <= len(soldier_ids) <= capacity:
        raise error_type(
            f"{label} moves between 1 and {capacity} soldiers per operation, "
            f"{len(soldier_ids)} requested"
        )
    if len(set(soldier_ids)) != len(soldier_ids):
        raise error_type("a soldier is repeated in the request")
