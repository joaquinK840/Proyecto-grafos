if __package__.startswith("backend."):
    from ..estructurasAux.registry.registry import Registry
    from .helicopter_settings import HelicopterSettings
else:
    from core.estructurasAux.registry.registry import Registry
    from core.helicoptero.helicopter_settings import HelicopterSettings


class Fleet:
    """The helicopters of one confrontation and their operations (point 9).

    It groups the fleet rules, the bought aircraft and the active flights, so
    ``Simulation`` does not hold them one by one.
    """

    def __init__(self, settings: HelicopterSettings):
        """Create an empty fleet.

        Receives:
            settings: HelicopterSettings of the scenario.
        Returns:
            None.
        """
        self._settings = settings
        self._helicopters = Registry("helicopter")
        self._flights = Registry("flight")

    def get_settings(self) -> HelicopterSettings:
        """Return the fleet rules.

        Receives: nothing.
        Returns:
            HelicopterSettings: limit, speed, costs and uses.
        """
        return self._settings

    def get_helicopters(self) -> Registry:
        """Return the bought aircraft.

        Receives: nothing.
        Returns:
            Registry: helicopters by id.
        """
        return self._helicopters

    def get_flights(self) -> Registry:
        """Return the operations that have not finished.

        Receives: nothing.
        Returns:
            Registry: Flight by id.
        """
        return self._flights

    def is_full(self) -> bool:
        """Tell whether the purchase limit was reached.

        Receives: nothing.
        Returns:
            bool: True when no more helicopters can be bought.
        """
        return len(self._helicopters) >= self._settings.max_count

    def flight_for_soldier(self, soldier_id: str):
        """Return the operation that currently owns a soldier.

        Receives:
            soldier_id: soldier to look for.
        Returns:
            Optional[Flight]: the flight that booked it (before the pickup) or
            carries it (after), or None.
        """
        return next((flight for flight in self._flights
                     if flight.has_soldier_in_operation(soldier_id)), None)
