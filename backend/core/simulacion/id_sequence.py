if __package__.startswith("backend."):
    from ...utils.number_validator import validate_identifier
else:
    from utils.number_validator import validate_identifier


class IdSequence:
    """Generates readable, unique identifiers per prefix.

    Every entity created during a confrontation (soldiers per specialty,
    engineers, helicopters, trips, flights, repair jobs) gets an id
    ``<prefix>-<number>`` from here, so the counting and the format live in
    one place. Numbers are zero padded so the lexicographic order of the ids
    is the creation order (``infantry-02`` < ``infantry-10``).
    """

    WIDTH = 2

    def __init__(self):
        """Create a sequence with every counter at zero.

        Receives: nothing.
        Returns:
            None.
        """
        self._counters = {}

    def next(self, prefix: str) -> str:
        """Return the next identifier of a prefix.

        Receives:
            prefix: kind of entity (``trip``, ``infantry``...).
        Returns:
            str: ``<prefix>-<number>`` with at least ``WIDTH`` digits.
        How it works:
            Each prefix has its own counter; O(1).
        Raises:
            TypeError / ValueError: if the prefix is not a non-empty string.
        """
        validate_identifier(prefix, "prefix")
        number = self._counters.get(prefix, 0) + 1
        self._counters[prefix] = number
        return f"{prefix}-{number:0{self.WIDTH}d}"
