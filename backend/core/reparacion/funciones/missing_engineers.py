def missing_engineers(queued: int, available: int, crew_size: int) -> int:
    """Return how many engineers must be bought to start the next repair.

    Receives:
        queued: destroyed bridges waiting in the repair queue.
        available: engineers waiting at the base.
        crew_size: N engineers each repair needs.
    Returns:
        int: 0 when nothing is queued or a crew can already leave;
        otherwise N - available.
    How it works:
        Only the next repair matters (the queue is served one crew at a
        time, in order), so the answer never exceeds N. O(1).
    """
    if queued == 0:
        return 0
    return max(0, crew_size - available)
