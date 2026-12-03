from dataclasses import dataclass
from typing import Optional

if __package__.startswith("backend."):
    from .event_kind import EventKind
else:
    from core.simulacion.event_kind import EventKind


@dataclass(frozen=True)
class ScheduledEvent:
    """An event waiting in the logical clock agenda.

    Attributes:
        time: logical clock instant (seconds) when it happens.
        kind: EventKind, which decides how it is handled and its priority
            against other events of the same instant.
        subject_id: what the event refers to when there can be several at
            once (the trip id of a TROOP_ARRIVAL); None for global events.
    """

    time: float
    kind: EventKind
    subject_id: Optional[str] = None
