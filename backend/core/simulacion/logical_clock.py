from typing import Optional

if __package__.startswith("backend."):
    from ..estructurasAux.heap.min_heap import MinHeap
    from .scheduled_event import ScheduledEvent
    from ...utils.tolerances import TIME_TOLERANCE
else:
    from core.estructurasAux.heap.min_heap import MinHeap
    from core.simulacion.scheduled_event import ScheduledEvent
    from utils.tolerances import TIME_TOLERANCE

# Event times are rounded to this many decimals, so instants that are equal
# on paper (a tick at 10.0 and an arrival at 10.0) are equal in the agenda.
_TIME_DECIMALS = 9


class LogicalClock:
    """Logical clock of the confrontation: current time + agenda of events.

    The time only advances when the simulation asks for it, independently of
    how often the interface draws (point 11). Pending events are kept in the
    project ``MinHeap`` ordered by (time, priority of the kind), so they are
    always processed in chronological order and, at the same instant, in the
    order required by point 11 (attacks, exit, time limit). Events with the
    same time and priority keep their scheduling order (the heap is FIFO on
    ties).

    Complexity: schedule and pop_next O(log n); peek_next and has_due O(1).
    """

    def __init__(self):
        """Create a clock at t = 0 with an empty agenda.

        Receives: nothing.
        Returns:
            None.
        """
        self._now = 0.0
        self._agenda = MinHeap()

    @property
    def now(self) -> float:
        """Return the current logical time.

        Receives: nothing.
        Returns:
            float: seconds since the start.
        """
        return self._now

    def schedule(self, event: ScheduledEvent) -> ScheduledEvent:
        """Add an event to the agenda.

        Receives:
            event: event to schedule (its time cannot be in the past).
        Returns:
            ScheduledEvent: the stored event, with its time rounded to
            nanoseconds so coincidences are detected exactly.
        Raises:
            ValueError: if the event is before the current time.
        """
        if event.time < self._now - TIME_TOLERANCE:
            raise ValueError(f"cannot schedule an event in the past ({event.time} < {self._now})")
        stored = ScheduledEvent(time=round(event.time, _TIME_DECIMALS), kind=event.kind,
                                subject_id=event.subject_id)
        self._agenda.push((stored.time, stored.kind.priority), stored)
        return stored

    def peek_next(self) -> Optional[ScheduledEvent]:
        """Return the next event without removing it.

        Receives: nothing.
        Returns:
            Optional[ScheduledEvent]: the earliest event, or None if empty.
        """
        return None if self._agenda.is_empty() else self._agenda.peek()[1]

    def has_due(self, until: float) -> bool:
        """Tell whether some event happens up to a given time.

        Receives:
            until: limit time (inclusive).
        Returns:
            bool: True if the earliest event is at or before ``until``.
        """
        upcoming = self.peek_next()
        return upcoming is not None and upcoming.time <= until + TIME_TOLERANCE

    def pop_next(self) -> ScheduledEvent:
        """Remove the earliest event and move the clock to its time.

        Receives: nothing.
        Returns:
            ScheduledEvent: the event to handle now.
        Raises:
            IndexError: if the agenda is empty.
        """
        _, event = self._agenda.pop()
        self._now = max(self._now, event.time)
        return event

    def advance_to(self, time: float) -> None:
        """Move the clock forward when no event remains before ``time``.

        Receives:
            time: new current time (never moves backwards).
        Returns:
            None.
        """
        self._now = max(self._now, round(time, _TIME_DECIMALS))

    def clear(self) -> None:
        """Drop every pending event (used when the confrontation ends).

        Receives: nothing.
        Returns:
            None.
        """
        self._agenda = MinHeap()

    def pending(self) -> int:
        """Return how many events are waiting.

        Receives: nothing.
        Returns:
            int: size of the agenda.
        """
        return self._agenda.size()
