from dataclasses import dataclass

if __package__.startswith("backend."):
    from .log_kind import LogKind
else:
    from core.simulacion.log_kind import LogKind


@dataclass(frozen=True)
class LogEntry:
    """One line of the simulation log.

    It records what happened and the data needed to explain why, so the
    interface can tell the user which operation occurred (point 13).

    Attributes:
        time: logical clock instant.
        kind: LogKind of the entry.
        data: plain values (strings, numbers, lists) describing the event.
    """

    time: float
    kind: LogKind
    data: dict
