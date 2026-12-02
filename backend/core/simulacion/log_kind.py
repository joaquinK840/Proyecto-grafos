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
    """

    SIMULATION_STARTED = "simulation_started"
    CONVOY_DECISION = "convoy_decision"
    CONVOY_ARRIVAL = "convoy_arrival"
    ATTACK = "attack"
    UNIT_DESTROYED = "unit_destroyed"
    FINISHED = "finished"
