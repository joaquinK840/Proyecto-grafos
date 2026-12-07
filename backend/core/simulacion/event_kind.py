from enum import Enum


class EventKind(Enum):
    """Kinds of events the logical clock coordinates.

    Values:
        COMBAT_TICK: a combat update (every ``combat_interval`` seconds).
        BRIDGE_REBUILT: a repair crew finishes rebuilding a bridge (point 8).
            The event carries the repair job id.
        TROOP_ARRIVAL: a ground trip (soldiers or a repair crew) reaches the
            end of an edge. The event carries the trip id.
        FLIGHT_ARRIVAL: a helicopter reaches a pickup, tower or base.
        CONVOY_ARRIVAL: the convoy reaches an intersection (exit check and
            next navigation decision).
        TIME_LIMIT: the time limit of the confrontation.

    A new kind of process is a new row here and in the handler table
    of ``advance_simulation``.
    """

    COMBAT_TICK = "combat_tick"
    BRIDGE_REBUILT = "bridge_rebuilt"
    TROOP_ARRIVAL = "troop_arrival"
    FLIGHT_ARRIVAL = "flight_arrival"
    CONVOY_ARRIVAL = "convoy_arrival"
    TIME_LIMIT = "time_limit"

    @property
    def priority(self) -> int:
        """Order among events that happen at the same instant.

        Receives: nothing.
        Returns:
            int: lower runs first. Point 11: "in temporal coincidences the
            attacks are resolved first, then the presence of living machines
            at the exit and finally the time limit". A rebuilt bridge comes
            right after the attacks, so the connectivity change is visible
            to every trip that reaches a vertex at that same instant. Troop
            arrivals go after it: a soldier that arrives at the instant of
            an update does not shoot in it ("en el siguiente instante de
            actualización de combate", point 5).
        """
        return _PRIORITY[self]


_PRIORITY = {
    EventKind.COMBAT_TICK: 0,
    EventKind.BRIDGE_REBUILT: 1,
    EventKind.TROOP_ARRIVAL: 2,
    EventKind.FLIGHT_ARRIVAL: 2,
    EventKind.CONVOY_ARRIVAL: 3,
    EventKind.TIME_LIMIT: 4,
}
