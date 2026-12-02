if __package__.startswith("backend."):
    from .logical_clock import LogicalClock
    from .log_entry import LogEntry
    from .simulation_errors import SimulationStateError
    from .simulation_status import SimulationStatus
    from ..tropa.soldier_type import SoldierType
    from .funciones.place_soldier import place_soldier
    from .funciones.remove_soldier import remove_soldier
    from .funciones.start_simulation import start_simulation
    from .funciones.advance_simulation import advance_simulation
    from ...utils.number_validator import validate_non_negative, validate_positive
else:
    from core.simulacion.logical_clock import LogicalClock
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.simulation_errors import SimulationStateError
    from core.simulacion.simulation_status import SimulationStatus
    from core.tropa.soldier_type import SoldierType
    from core.simulacion.funciones.place_soldier import place_soldier
    from core.simulacion.funciones.remove_soldier import remove_soldier
    from core.simulacion.funciones.start_simulation import start_simulation
    from core.simulacion.funciones.advance_simulation import advance_simulation
    from utils.number_validator import validate_non_negative, validate_positive


class Simulation:
    """Live state of one confrontation, driven by the logical clock (point 11).

    It owns the maze, the built towers (with their soldiers), the convoy,
    the scenario coefficients, the clock with its agenda, the state, the
    rewards earned and the log. It only stores data; every operation is
    delegated to ``simulacion/funciones``.
    """

    def __init__(self, maze, towers: list, convoy, alpha: float, beta: float,
                 combat_interval: float, time_limit: float):
        """Create a confrontation in SETUP state (clock stopped at 0).

        Receives:
            maze: GraphGM where the convoy moves.
            towers: Tower list built from the plan (they never move).
            convoy: Convoy at the maze entry.
            alpha: α >= 0 of the danger weight.
            beta: β >= 0 of the effective range.
            combat_interval: seconds between combat updates (> 0).
            time_limit: seconds until victory by resistance (> 0).
        Returns:
            None.
        Raises:
            TypeError / ValueError: if a coefficient is out of its domain.
        """
        self._maze = maze
        self._towers = list(towers)
        self._convoy = convoy
        self._alpha = validate_non_negative(alpha, "alpha")
        self._beta = validate_non_negative(beta, "beta")
        self._combat_interval = validate_positive(combat_interval, "combat_interval")
        self._time_limit = validate_positive(time_limit, "time_limit")
        self._clock = LogicalClock()
        self._status = SimulationStatus.SETUP
        self._rewards = 0
        self._log = []
        self._last_decision = None
        self._combat_index = 0
        self._soldier_counters = {}

    # ----- queries -----

    def get_maze(self):
        """Return the maze GM.

        Receives: nothing.
        Returns:
            GraphGM: the maze.
        """
        return self._maze

    def get_towers(self) -> list:
        """Return the built towers.

        Receives: nothing.
        Returns:
            list[Tower]: in plan order.
        """
        return list(self._towers)

    def get_convoy(self):
        """Return the enemy formation.

        Receives: nothing.
        Returns:
            Convoy: the convoy.
        """
        return self._convoy

    def get_alpha(self) -> float:
        """Return α of the danger weight.

        Receives: nothing.
        Returns:
            float: α.
        """
        return self._alpha

    def get_beta(self) -> float:
        """Return β of the effective range.

        Receives: nothing.
        Returns:
            float: β.
        """
        return self._beta

    def get_combat_interval(self) -> float:
        """Return the seconds between combat updates.

        Receives: nothing.
        Returns:
            float: interval.
        """
        return self._combat_interval

    def get_time_limit(self) -> float:
        """Return the seconds until victory by resistance.

        Receives: nothing.
        Returns:
            float: time limit.
        """
        return self._time_limit

    def get_clock(self) -> LogicalClock:
        """Return the logical clock.

        Receives: nothing.
        Returns:
            LogicalClock: clock and agenda.
        """
        return self._clock

    def get_time(self) -> float:
        """Return the current logical time.

        Receives: nothing.
        Returns:
            float: seconds since the start.
        """
        return self._clock.now

    def get_status(self) -> SimulationStatus:
        """Return the state of the confrontation.

        Receives: nothing.
        Returns:
            SimulationStatus: current state.
        """
        return self._status

    def get_rewards(self) -> int:
        """Return the rewards earned by destroying machines.

        Receives: nothing.
        Returns:
            int: total earned (each machine pays once).
        """
        return self._rewards

    def get_log(self) -> list:
        """Return the whole log.

        Receives: nothing.
        Returns:
            list[LogEntry]: in chronological order.
        """
        return list(self._log)

    def get_last_decision(self):
        """Return the last navigation decision of the convoy.

        Receives: nothing.
        Returns:
            Optional[NavigationDecision]: None before the first decision.
        """
        return self._last_decision

    def find_tower(self, tower_id: str):
        """Return a built tower by id.

        Receives:
            tower_id: id of its GE position.
        Returns:
            Optional[Tower]: the tower, or None if it is not a built tower.
        """
        return next((tower for tower in self._towers if tower.get_id() == tower_id), None)

    # ----- operations (delegated to funciones/) -----

    def place_soldier(self, tower_id: str, soldier_type: SoldierType):
        """Place a new soldier directly in a tower (only before starting).

        Receives:
            tower_id: tower that receives it.
            soldier_type: specialty.
        Returns:
            Soldier: the new soldier.
        How it works:
            Delegates to ``funciones.place_soldier``.
        """
        return place_soldier(self, tower_id, soldier_type)

    def remove_soldier(self, soldier_id: str):
        """Remove a soldier from its tower (only before starting).

        Receives:
            soldier_id: soldier to remove.
        Returns:
            Soldier: the removed soldier.
        How it works:
            Delegates to ``funciones.remove_soldier``.
        """
        return remove_soldier(self, soldier_id)

    def start(self) -> None:
        """Start the logical clock.

        Receives: nothing.
        Returns:
            None.
        How it works:
            Delegates to ``funciones.start_simulation``.
        """
        start_simulation(self)

    def advance(self, seconds: float) -> list:
        """Advance the logical clock.

        Receives:
            seconds: logical seconds to advance (> 0).
        Returns:
            list[LogEntry]: entries produced during this advance.
        How it works:
            Delegates to ``funciones.advance_simulation``.
        """
        return advance_simulation(self, seconds)

    # ----- state changes used only by simulacion/funciones -----

    def set_status(self, status: SimulationStatus) -> None:
        """Change the state.

        Receives:
            status: new state.
        Returns:
            None.
        """
        self._status = status

    def add_rewards(self, amount: int) -> None:
        """Add earned rewards.

        Receives:
            amount: reward of the destroyed machines.
        Returns:
            None.
        """
        self._rewards += amount

    def record(self, entry: LogEntry) -> None:
        """Append an entry to the log.

        Receives:
            entry: LogEntry to keep.
        Returns:
            None.
        """
        self._log.append(entry)

    def set_last_decision(self, decision) -> None:
        """Remember the last navigation decision of the convoy.

        Receives:
            decision: NavigationDecision.
        Returns:
            None.
        """
        self._last_decision = decision

    def next_combat_time(self) -> float:
        """Return the time of the next combat update.

        Receives: nothing.
        Returns:
            float: k · combat_interval for the next k.
        How it works:
            The time is computed from an index instead of adding the
            interval again and again, so 0.1 s steps never drift because
            of floating point rounding.
        """
        self._combat_index += 1
        return self._combat_index * self._combat_interval

    def next_soldier_id(self, soldier_type: SoldierType) -> str:
        """Return a new soldier id for a specialty.

        Receives:
            soldier_type: specialty.
        Returns:
            str: ``<type>-<number>`` with zero padding (``infantry-01``).
        """
        count = self._soldier_counters.get(soldier_type, 0) + 1
        self._soldier_counters[soldier_type] = count
        return f"{soldier_type.value}-{count:02d}"

    def get_soldiers(self) -> list:
        """Return every stationed soldier.

        Receives: nothing.
        Returns:
            list[Soldier]: occupants of all the towers.
        """
        return [soldier for tower in self._towers for soldier in tower.get_occupants()]

    def require_status(self, *allowed: SimulationStatus) -> None:
        """Fail if the confrontation is not in one of the allowed states.

        Receives:
            allowed: states where the operation is valid.
        Returns:
            None.
        Raises:
            SimulationStateError: otherwise.
        """
        if self._status not in allowed:
            expected = ", ".join(status.value for status in allowed)
            raise SimulationStateError(
                f"operation not allowed in state {self._status.value} (expected {expected})"
            )
