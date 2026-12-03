from enum import Enum


class TripStep(Enum):
    """What a transport did when it reached an intermediate vertex.

    Values:
        CONTINUED: its planned route was still valid and it entered the next
            edge.
        REROUTED: an edge of its route stopped being available (for example
            a destroyed bridge), so it computed a new route from this vertex.
        STALLED: no route to the destination exists; it waits at the vertex.
    """

    CONTINUED = "continued"
    REROUTED = "rerouted"
    STALLED = "stalled"
