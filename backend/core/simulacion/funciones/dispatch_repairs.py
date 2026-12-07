if __package__.startswith("backend."):
    from ...reparacion.funciones.next_repairable import next_repairable
    from ...reparacion.repair_job import RepairJob
    from .launch_repair_crew import launch_repair_crew
    from .record_repair_waiting import record_repair_waiting
else:
    from core.reparacion.funciones.next_repairable import next_repairable
    from core.reparacion.repair_job import RepairJob
    from core.simulacion.funciones.launch_repair_crew import launch_repair_crew
    from core.simulacion.funciones.record_repair_waiting import record_repair_waiting


def dispatch_repairs(simulation, time: float) -> list:
    """Send crews of engineers to the queued bridges, in order of arrival.

    Receives:
        simulation: Simulation with the repair board.
        time: current instant (departure of the crews).
    Returns:
        list[RepairJob]: the repairs dispatched now.
    How it works:
        Team decision for point 8: repairs are automatic and follow the
        order in which bridges fell (FIFO queue). While the queue has a
        bridge and at least N engineers wait at the base:
          1. ``next_repairable`` takes the first queued bridge that can be
             reached on foot (and the end where the crew works);
          2. the first N idle engineers (by id) form the crew of a new
             RepairJob;
          3. ``launch_repair_crew`` sends them.
        When bridges are still queued but the crew is incomplete, or none of
        them can be reached, ``record_repair_waiting`` explains it. It is
        called when a bridge falls, when an engineer is bought and when a
        crew comes back, so it never floods the log.
        Complexity per dispatched crew O(E log E + q · (V + E) log V).
    """
    repairs = simulation.get_repairs()
    crew_size = repairs.get_settings().crew_size
    dispatched = []
    while not repairs.get_queue().is_empty():
        idle = repairs.idle_engineers()
        if len(idle) < crew_size:
            record_repair_waiting(simulation, time, len(idle), unreachable=False)
            break
        found = next_repairable(repairs.get_queue(), simulation.get_elevated(),
                                simulation.get_base().get_id())
        if found is None:
            record_repair_waiting(simulation, time, len(idle), unreachable=True)
            break
        bridge, site, route = found
        job = RepairJob(simulation.get_ids().next("repair"), bridge, site, idle[:crew_size])
        repairs.get_jobs().add(job)
        dispatched.append(job)
        launch_repair_crew(simulation, job, route, time)
    return dispatched
