if __package__.startswith("backend."):
    from .schedule_trip_arrival import schedule_trip_arrival
else:
    from core.simulacion.funciones.schedule_trip_arrival import schedule_trip_arrival


def launch_trip(simulation, trip, time: float) -> None:
    """Put a new ground trip on its way.

    Receives:
        simulation: Simulation that owns the trips and the clock.
        trip: new Trip whose units already left their places.
        time: departure instant.
    Returns:
        None.
    How it works:
        Enters the first edge, registers the trip and schedules the end of
        that edge. Shared by the soldier transports and the repair crews
        (outbound and return), so a trip always starts the same way.
        O(log n) in the agenda.
    """
    trip.start_leg(time)
    simulation.get_trips().add(trip)
    schedule_trip_arrival(simulation, trip)
