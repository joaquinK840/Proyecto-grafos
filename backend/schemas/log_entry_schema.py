from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.simulacion.log_entry import LogEntry
else:
    from core.simulacion.log_entry import LogEntry


class LogEntryResponse(BaseModel):
    """API representation of one simulation log entry.

    Attributes:
        time: logical clock instant.
        kind: value of a `LogKind` (simulation, convoy, combat,
            purchases, transports, repairs and flights; see
            `core/simulacion/log_kind.py` for the full list).
        data: plain values that explain the entry.
    """

    time: float
    kind: str
    data: dict

    @classmethod
    def from_entity(cls, entry: LogEntry) -> "LogEntryResponse":
        """Build the response from a core log entry.

        Receives:
            entry: LogEntry.
        Returns:
            LogEntryResponse: serializable representation.
        """
        return cls(time=entry.time, kind=entry.kind.value, data=dict(entry.data))
