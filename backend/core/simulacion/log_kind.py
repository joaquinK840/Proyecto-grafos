from enum import Enum


class LogKind(Enum):
    """Kinds of entries in the simulation log.

    Values:
        SIMULATION_STARTED: the clock started.
        CONVOY_DECISION: the convoy chose its next corridor (and why).
        CONVOY_ARRIVAL: the convoy reached an intersection.
        ATTACK: a soldier attacked.
        UNIT_DESTROYED: a machine was destroyed (and its reward earned).
        FINISHED: the confrontation ended with a result.
        SOLDIER_RECRUITED: a soldier was bought and appeared at the base.
        TRANSPORT_ORDERED: a ground transport was accepted (route, mode, ETA).
        TRANSPORT_REROUTED: a transport changed its route at a vertex
            because an edge stopped being available.
        TRANSPORT_STALLED: a transport stopped at a vertex without a route.
        TRANSPORT_RESUMED: a stopped transport found a route again.
        TRANSPORT_COMPLETED: a transport reached its destination.
        ENGINEER_RECRUITED: an engineer was bought and appeared at the base.
        HELICOPTER_RECRUITED: a helicopter was bought and appeared at the base.
        BRIDGE_DESTROYED: a motorcycle finished crossing a bridge and its
            resistance reached zero (point 8); the bridge joins the repair
            queue.
        REPAIR_WAITING: bridges are queued but there are not enough
            engineers at the base (or none can be reached on foot).
        REPAIR_DISPATCHED: a crew left the base towards a destroyed bridge.
        REPAIR_STARTED: the crew reached the bridge and started working.
        BRIDGE_REBUILT: the bridge got its maximum resistance back.
        ENGINEERS_RETURNED: a crew is back at the base and available.
        FLIGHT_ORDERED / FLIGHT_PICKUP / FLIGHT_DISTRIBUTION /
        FLIGHT_COMPLETED / FLIGHT_CANCELLED: helicopter operation progress.
        TOWER_BUILT: the player built a tower on a GE candidate.
        WAVE_STARTED: a new enemy wave appeared at the maze entry.
        WAVE_DEFEATED: every machine of a wave was destroyed.
    """

    SIMULATION_STARTED = "simulation_started"
    CONVOY_DECISION = "convoy_decision"
    CONVOY_ARRIVAL = "convoy_arrival"
    ATTACK = "attack"
    UNIT_DESTROYED = "unit_destroyed"
    FINISHED = "finished"
    SOLDIER_RECRUITED = "soldier_recruited"
    TRANSPORT_ORDERED = "transport_ordered"
    TRANSPORT_REROUTED = "transport_rerouted"
    TRANSPORT_STALLED = "transport_stalled"
    TRANSPORT_RESUMED = "transport_resumed"
    TRANSPORT_COMPLETED = "transport_completed"
    ENGINEER_RECRUITED = "engineer_recruited"
    HELICOPTER_RECRUITED = "helicopter_recruited"
    BRIDGE_DESTROYED = "bridge_destroyed"
    REPAIR_WAITING = "repair_waiting"
    REPAIR_DISPATCHED = "repair_dispatched"
    REPAIR_STARTED = "repair_started"
    BRIDGE_REBUILT = "bridge_rebuilt"
    ENGINEERS_RETURNED = "engineers_returned"
    FLIGHT_ORDERED = "flight_ordered"
    FLIGHT_PICKUP = "flight_pickup"
    FLIGHT_DISTRIBUTION = "flight_distribution"
    FLIGHT_COMPLETED = "flight_completed"
    FLIGHT_CANCELLED = "flight_cancelled"
    TOWER_BUILT = "tower_built"
    WAVE_STARTED = "wave_started"
    WAVE_DEFEATED = "wave_defeated"
