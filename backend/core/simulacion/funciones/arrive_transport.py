if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind


def arrive_transport(simulation, trip, vertex, time: float) -> None:
    """Finish a soldier transport at its destination (point 7).

    Receives:
        simulation: Simulation.
        trip: completed TRANSPORT Trip.
        vertex: destination VertexGE.
        time: arrival instant.
    Returns:
        None.
    How it works:
        - Built tower: ``Tower.arrive`` turns each reservation into an
          occupation; the soldier attacks from the NEXT combat update
          (point 5), because ``can_attack`` requires a time strictly after
          the arrival and troop arrivals run after the combat update of the
          same instant.
        - Any other vertex: the soldiers stand there (``stand_at``) and can
          receive new orders.
    """
    tower = simulation.find_tower(vertex.get_id())
    for soldier in trip.get_units():
        if tower is not None:
            tower.arrive(soldier, time)
        else:
            soldier.stand_at(vertex.get_id(), vertex.is_base())
    simulation.record(LogEntry(time, LogKind.TRANSPORT_COMPLETED, {
        "trip_id": trip.get_id(),
        "destination": vertex.get_id(),
        "soldier_ids": [soldier.get_id() for soldier in trip.get_units()],
        "is_tower": tower is not None,
    }))
