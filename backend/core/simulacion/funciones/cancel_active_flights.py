if __package__.startswith("backend."):
    from ..log_kind import LogKind
    from .close_flight import close_flight
else:
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.close_flight import close_flight


def cancel_active_flights(simulation, time: float) -> None:
    """Close every helicopter operation still in progress when the game ends.

    Receives:
        simulation: Simulation that is finishing.
        time: instant of the end.
    Returns:
        None.
    How it works:
        "Al terminar se detendrán las actualizaciones" (point 11), so no
        flight may stay half done:
          - passengers not collected yet are released where they are;
          - soldiers on board return to the base;
          - the tower places still reserved are cancelled;
          - ``close_flight`` charges the operation (its use was consumed)
            and records the cancellation.
    """
    for flight in simulation.get_fleet().get_flights():
        onboard = flight.cancel()
        for soldier in flight.get_passengers():
            soldier.release_flight_reservation()
        for soldier_id, tower in flight.get_reserved_towers().items():
            tower.cancel_reservation(soldier_id)
        close_flight(simulation, flight, onboard, time, LogKind.FLIGHT_CANCELLED,
                     {"reason": "simulation_finished"})
