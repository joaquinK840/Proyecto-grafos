if __package__.startswith("backend."):
    from ...estructurasAux.queue.queue import queue
    from .choose_repair_site import choose_repair_site
else:
    from core.estructurasAux.queue.queue import queue
    from core.reparacion.funciones.choose_repair_site import choose_repair_site


def next_repairable(pending: queue, elevated, base_id: str):
    """Take the first bridge of the repair queue that a crew can reach.

    Receives:
        pending: FIFO ``queue`` of destroyed bridges, in order of
            destruction (modified in place).
        elevated: GraphGE of the confrontation.
        base_id: GE base, where crews leave from.
    Returns:
        tuple[EdgeGE, VertexGE, Optional[PathResult]] | None: the bridge, the
        end where the crew will work and the walking route (None when the
        end is the base); None if no queued bridge can be reached now.
    How it works:
        Bridges are repaired "por orden de llegada": the queue is walked
        from the front with ``choose_repair_site``. The first reachable
        bridge leaves the queue; the ones before it (unreachable on foot for
        now) are put back in the same order, so a blocked bridge never
        blocks the next one and keeps its turn for later attempts. The
        queue is rebuilt by dequeuing and enqueuing, O(1) each, so no
        removal from the middle is needed. Complexity
        O(q · (V + E) log V) for q queued bridges.
    """
    kept = []
    found = None
    while not pending.is_empty():
        bridge = pending.dequeue()
        if found is None:
            site = choose_repair_site(elevated, bridge, base_id)
            if site is not None:
                found = (bridge, site[0], site[1])
                continue
        kept.append(bridge)
    for bridge in kept:
        pending.enqueue(bridge)
    return found
