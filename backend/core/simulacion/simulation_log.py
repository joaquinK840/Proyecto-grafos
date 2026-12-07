if __package__.startswith("backend."):
    from .log_entry import LogEntry
else:
    from core.simulacion.log_entry import LogEntry


class SimulationLog:
    """Chronological log of a confrontation (what happened and why, point 13).

    Besides appending entries, it answers "which entries did this action
    produce?" (``since``), which every operation of the API needs, so that
    bookkeeping is not repeated in each service function. It behaves like a
    read-only list (len, iteration, indexing and slicing).
    """

    def __init__(self):
        """Create an empty log.

        Receives: nothing.
        Returns:
            None.
        """
        self._entries = []

    def record(self, entry: LogEntry) -> None:
        """Append an entry.

        Receives:
            entry: LogEntry to keep.
        Returns:
            None.
        """
        self._entries.append(entry)

    def since(self, index: int) -> list:
        """Return the entries recorded from a position on.

        Receives:
            index: length of the log before an action (``len(log)``).
        Returns:
            list[LogEntry]: the entries that action produced.
        """
        return self._entries[index:]

    def __len__(self) -> int:
        """Return how many entries were recorded.

        Receives: nothing.
        Returns:
            int: size.
        """
        return len(self._entries)

    def __iter__(self):
        """Iterate the entries in chronological order.

        Receives: nothing.
        Returns:
            Iterator over a copy of the entries.
        """
        return iter(list(self._entries))

    def __getitem__(self, position):
        """Read an entry or a slice, like a list.

        Receives:
            position: int index or slice.
        Returns:
            LogEntry or list[LogEntry].
        """
        return self._entries[position]
