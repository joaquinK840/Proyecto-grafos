from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.simulacion.log_entry import LogEntry
else:
    from core.simulacion.log_entry import LogEntry


class LogEntryResponse(BaseModel):
    """API representation of one simulation log entry.

    Attributes:
        time: logical clock instant.
        kind: entry kind (attack, convoy_decision, convoy_arrival,
            unit_destroyed, simulation_started, finished).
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
