def land_soldiers(simulation, soldiers: list, vertex, time: float) -> bool:
    """Put arriving soldiers at a GE vertex.

    Receives:
        simulation: Simulation that owns the towers.
        soldiers: Soldier list that arrives.
        vertex: VertexGE reached.
        time: arrival instant.
    Returns:
        bool: True if the vertex is a built tower.
    How it works:
        In a built tower ``Tower.arrive`` uses each reservation (or a free
        place) and the soldier attacks from the next combat update (point
        5); anywhere else the soldiers stand there (``stand_at``) and can
        receive new orders. Shared by ground transports and flights.
    """
    tower = simulation.find_tower(vertex.get_id())
    for soldier in soldiers:
        if tower is not None:
            tower.arrive(soldier, time)
        else:
            soldier.stand_at(vertex.get_id(), vertex.is_base())
    return tower is not None
