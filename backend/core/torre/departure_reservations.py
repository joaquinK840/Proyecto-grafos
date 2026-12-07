class DepartureReservations:
    """Places of a tower reserved for soldiers who are still inside it.

    A helicopter can collect a group from a tower and bring some of them
    back to that same tower (point 9). Their places must be reserved when
    the flight is authorized (so simultaneous operations cannot overfill the
    tower), but they only count once the group has left: before that, the
    soldiers still occupy their own places. This auxiliary class of
    ``Tower`` keeps those conditional reservations apart, grouped by the
    operation that will make the group leave, so the tower only asks it how
    many of them do not count yet.
    """

    def __init__(self):
        """Create an empty set of conditional reservations.

        Receives: nothing.
        Returns:
            None.
        """
        self._operation_of = {}
        self._active = set()

    def add(self, soldier_id: str, operation_id: str) -> None:
        """Hold a place that opens when an operation collects its group.

        Receives:
            soldier_id: soldier the place is for.
            operation_id: operation (flight) that will make the group leave.
        Returns:
            None.
        """
        self._operation_of[soldier_id] = operation_id

    def activate(self, operation_id: str) -> None:
        """Start counting the places of an operation (its group has left).

        Receives:
            operation_id: operation whose group left the tower.
        Returns:
            None.
        """
        if operation_id in self._operation_of.values():
            self._active.add(operation_id)

    def pending_count(self) -> int:
        """Return how many conditional places do not count yet.

        Receives: nothing.
        Returns:
            int: places whose group has not left the tower. O(r).
        """
        return sum(operation not in self._active for operation in self._operation_of.values())

    def release(self, soldier_id: str) -> None:
        """Forget the place of a soldier (it arrived or was cancelled).

        Receives:
            soldier_id: soldier whose place is released; unknown ids are
                ignored (most reservations are not conditional).
        Returns:
            None.
        How it works:
            When the last place of an operation is released, the operation
            marker is dropped too, so the set never keeps stale entries.
        """
        operation_id = self._operation_of.pop(soldier_id, None)
        if operation_id is not None and operation_id not in self._operation_of.values():
            self._active.discard(operation_id)
