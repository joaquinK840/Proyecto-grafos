from dataclasses import dataclass


@dataclass(frozen=True)
class SpanningTreeResult:
    """Immutable tree and base-access times for the reachable GE component."""

    vertex_ids: tuple[str, ...]
    edge_ids: tuple[str, ...]
    access_times: tuple[tuple[str, float], ...]

    def access_time_to(self, vertex_id: str) -> float:
        """Return the time from the base to a vertex along this tree."""
        for current_id, access_time in self.access_times:
            if current_id == vertex_id:
                return access_time
        raise KeyError(f"vertex {vertex_id} is not in the spanning tree")
