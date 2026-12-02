from enum import Enum


class EventKind(Enum):
    """Kinds of events the logical clock coordinates.

    Values:
        COMBAT_TICK: a combat update (every ``combat_interval`` seconds).
        CONVOY_ARRIVAL: the convoy reaches an intersection (exit check and
            next navigation decision).
        TIME_LIMIT: the time limit of the confrontation.

    Future processes (soldier transport, flights, bridge reconstruction)
    are added as new rows here and in the handler table.
    """

    COMBAT_TICK = "combat_tick"
    CONVOY_ARRIVAL = "convoy_arrival"
    TIME_LIMIT = "time_limit"

    @property
    def priority(self) -> int:
        """Order among events that happen at the same instant.

        Receives: nothing.
        Returns:
            int: lower runs first. Point 11: "in temporal coincidences the
            attacks are resolved first, then the presence of living machines
            at the exit and finally the time limit".
        """
        return _PRIORITY[self]


_PRIORITY = {
    EventKind.COMBAT_TICK: 0,
    EventKind.CONVOY_ARRIVAL: 1,
    EventKind.TIME_LIMIT: 2,
}
