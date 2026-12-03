from typing import Optional

if __package__.startswith("backend."):
    from .logical_clock import LogicalClock
    from .log_entry import LogEntry
    from .simulation_errors import SimulationStateError
    from .simulation_status import SimulationStatus
    from ..arista.GE.travel_mode import TravelMode
    from ..estructurasAux.queue.queue import queue
    from ..helicoptero.helicopter_settings import HelicopterSettings
    from ..reparacion.repair_settings import RepairSettings
    from ..tropa.soldier_purchase_costs import SoldierPurchaseCosts
    from ..tropa.soldier_type import SoldierType
    from .funciones.recruit_helicopter import recruit_helicopter
    from .funciones.recruit_engineer import recruit_engineer
    from .funciones.recruit_soldier import recruit_soldier
    from .funciones.order_transport import order_transport
    from .funciones.order_flight import order_flight
    from .funciones.retry_stalled_trips import retry_stalled_trips
    from .funciones.start_simulation import start_simulation
    from .funciones.advance_simulation import advance_simulation
    from ...utils.number_validator import validate_non_negative, validate_positive
else:
    from core.simulacion.logical_clock import LogicalClock
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.simulation_errors import SimulationStateError
    from core.simulacion.simulation_status import SimulationStatus
    from core.arista.GE.travel_mode import TravelMode
    from core.estructurasAux.queue.queue import queue
    from core.helicoptero.helicopter_settings import HelicopterSettings
    from core.reparacion.repair_settings import RepairSettings
    from core.tropa.soldier_purchase_costs import SoldierPurchaseCosts
    from core.tropa.soldier_type import SoldierType
    from core.simulacion.funciones.recruit_helicopter import recruit_helicopter
    from core.simulacion.funciones.recruit_engineer import recruit_engineer
    from core.simulacion.funciones.recruit_soldier import recruit_soldier
    from core.simulacion.funciones.order_transport import order_transport
    from core.simulacion.funciones.order_flight import order_flight
    from core.simulacion.funciones.retry_stalled_trips import retry_stalled_trips
    from core.simulacion.funciones.start_simulation import start_simulation
    from core.simulacion.funciones.advance_simulation import advance_simulation
    from utils.number_validator import validate_non_negative, validate_positive


class Simulation:
    """Live state of one confrontation, driven by the logical clock (point 11).

    It owns the maze, its own copy of the elevated graph (bridges wear down
    and are rebuilt here, never in the loaded scenario), the built towers
    (with their soldiers), every bought soldier and engineer, the active
    trips, the repair queue and jobs, the convoy, the budget, the scenario
    coefficients, the clock with its agenda, the state, the rewards earned
    and the log. It only stores data; every operation is delegated to
    ``simulacion/funciones``.
    """

    def __init__(self, maze, elevated, towers: list, convoy, budget, alpha: float, beta: float,
                 combat_interval: float, time_limit: float,
                 repairs: RepairSettings = RepairSettings(),
                 helicopters: Optional[list] = None,
                 helicopter_settings: Optional[HelicopterSettings] = None,
                 soldier_purchase_costs: Optional[SoldierPurchaseCosts] = None):
        """Create a confrontation in SETUP state (clock stopped at 0).

        Receives:
            maze: GraphGM where the convoy moves.
            elevated: GraphGE of this confrontation (it has the base).
            towers: Tower list built from the plan (they never move).
            convoy: Convoy at the maze entry.
            budget: Budget with the initial amount of the scenario.
            alpha: α >= 0 of the danger weight.
            beta: β >= 0 of the effective range.
            combat_interval: seconds between combat updates (> 0).
            time_limit: seconds until victory by resistance (> 0).
            repairs: RepairSettings (rebuild time, crew size, engineer cost).
            helicopters: aircraft already owned by the resistance.
            helicopter_settings: fleet limit, purchase and flight costs.
            soldier_purchase_costs: prices for each soldier specialty.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if a coefficient is out of its domain.
        """
        self._maze = maze
        self._elevated = elevated
        self._towers = list(towers)
        self._convoy = convoy
        self._budget = budget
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
        self._soldiers = {}
        self._trips = {}
        self._trip_counter = 0
        self._helicopters = {
            helicopter.get_id(): helicopter for helicopter in (helicopters or [])
        }
        self._helicopter_counter = len(self._helicopters)
        self._helicopter_settings = helicopter_settings or HelicopterSettings()
        self._soldier_purchase_costs = soldier_purchase_costs or SoldierPurchaseCosts()
        self._flights = {}
        self._flight_counter = 0
        self._repairs = repairs
        self._engineers = {}
        self._repair_queue = queue()
        self._jobs = {}
        self._engineer_counter = 0
        self._job_counter = 0

    # ----- queries -----

    def get_maze(self):
        """Return the maze GM.

        Receives: nothing.
        Returns:
            GraphGM: the maze.
        """
        return self._maze

    def get_elevated(self):
        """Return the elevated graph GE.

        Receives: nothing.
        Returns:
            GraphGE: positions, paths and bridges of the soldiers.
        """
        return self._elevated

    def get_budget(self):
        """Return the budget of the confrontation.

        Receives: nothing.
        Returns:
            Budget: available and reserved money.
        """
        return self._budget

    def get_soldiers(self) -> list:
        """Return every bought soldier.

        Receives: nothing.
        Returns:
            list[Soldier]: in purchase order (at the base, at a position,
            in transit or in a tower).
        """
        return list(self._soldiers.values())

    def get_soldier_registry(self) -> dict:
        """Return the bought soldiers by id.

        Receives: nothing.
        Returns:
            dict[str, Soldier]: copy of the registry, for O(1) lookups.
        """
        return dict(self._soldiers)

    def get_repair_settings(self) -> RepairSettings:
        """Return the reconstruction rules of the scenario.

        Receives: nothing.
        Returns:
            RepairSettings: rebuild time, crew size and engineer cost.
        """
        return self._repairs

    def get_engineers(self) -> list:
        """Return every bought engineer.

        Receives: nothing.
        Returns:
            list[Engineer]: in purchase order.
        """
        return list(self._engineers.values())

    def get_repair_queue(self):
        """Return the FIFO queue of destroyed bridges waiting for a crew.

        Receives: nothing.
        Returns:
            queue: the live queue (used by ``dispatch_repairs``).
        """
        return self._repair_queue

    def get_queued_bridges(self) -> list:
        """Return the bridges waiting for a crew, in order.

        Receives: nothing.
        Returns:
            list[EdgeGE]: front of the queue first.
        """
        return list(self._repair_queue)

    def get_jobs(self) -> list:
        """Return the repairs in progress.

        Receives: nothing.
        Returns:
            list[RepairJob]: travelling, repairing or returning, in order.
        """
        return list(self._jobs.values())

    def find_job(self, job_id: str):
        """Return a repair in progress by id.

        Receives:
            job_id: identifier of the job.
        Returns:
            Optional[RepairJob]: the job, or None if it finished.
        """
        return self._jobs.get(job_id)

    def get_trips(self) -> list:
        """Return the ground transports that have not finished.

        Receives: nothing.
        Returns:
            list[Trip]: moving or stalled, in order of creation.
        """
        return list(self._trips.values())

    def get_helicopters(self) -> list:
        """Return every helicopter assigned to this confrontation."""
        return list(self._helicopters.values())

    def get_helicopter_settings(self) -> HelicopterSettings:
        """Return the purchase and operation rules for the helicopter fleet."""
        return self._helicopter_settings

    def get_soldier_purchase_costs(self) -> SoldierPurchaseCosts:
        """Return the purchase prices configured for soldier specialties."""
        return self._soldier_purchase_costs

    def find_helicopter(self, helicopter_id: str):
        """Return a configured helicopter by id, if it exists."""
        return self._helicopters.get(helicopter_id)

    def get_flights(self) -> list:
        """Return helicopter operations that have not completed."""
        return list(self._flights.values())

    def find_flight(self, flight_id: str):
        """Return an active flight by id."""
        return self._flights.get(flight_id)

    def find_soldier(self, soldier_id: str):
        """Return a bought soldier by id, if it exists."""
        return self._soldiers.get(soldier_id)

    def find_flight_for_soldier(self, soldier_id: str):
        """Return the active flight that currently owns a soldier."""
        return next(
            (flight for flight in self._flights.values()
             if flight.has_soldier_in_operation(soldier_id)),
            None,
        )

    def find_trip(self, trip_id: str):
        """Return an active transport by id.

        Receives:
            trip_id: identifier of the transport.
        Returns:
            Optional[Trip]: the transport, or None if it finished or never
            existed.
        """
        return self._trips.get(trip_id)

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

    def recruit_soldier(self, soldier_type: SoldierType):
        """Buy a soldier, who appears at the base.

        Receives:
            soldier_type: specialty to buy.
        Returns:
            Soldier: the new soldier.
        How it works:
            Delegates to ``funciones.recruit_soldier``.
        """
        return recruit_soldier(self, soldier_type)

    def recruit_engineer(self):
        """Buy an engineer, who appears at the base.

        Receives: nothing.
        Returns:
            Engineer: the new engineer.
        How it works:
            Delegates to ``funciones.recruit_engineer``.
        """
        return recruit_engineer(self)

    def recruit_helicopter(self):
        """Buy a helicopter, which appears at the base."""
        return recruit_helicopter(self)

    def order_transport(self, origin_id: str, destination_id: str, mode: TravelMode,
                        soldier_ids: list):
        """Send soldiers by ground from one GE position to another.

        Receives:
            origin_id: position where the soldiers are.
            destination_id: position where they go.
            mode: FOOT (1 soldier) or MOTO (1 or 2).
            soldier_ids: soldiers to move.
        Returns:
            Trip: the accepted transport.
        How it works:
            Delegates to ``funciones.order_transport``.
        """
        return order_transport(self, origin_id, destination_id, mode, soldier_ids)

    def order_flight(self, helicopter_id: str, origin_id: str, destination_id: str,
                     soldier_ids: list):
        """Order a helicopter pickup, distribution and return operation."""
        return order_flight(self, helicopter_id, origin_id, destination_id, soldier_ids)

    def retry_stalled_trips(self) -> list:
        """Retry the transports stopped without a route.

        Receives: nothing.
        Returns:
            list[Trip]: transports that found a route again.
        How it works:
            Delegates to ``funciones.retry_stalled_trips``. The bridge
            reconstruction of point 8 will call it on every connectivity
            change.
        """
        return retry_stalled_trips(self, self.get_time())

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
        """Add earned rewards to the total and to the available budget.

        Receives:
            amount: reward of the destroyed machines.
        Returns:
            None.
        How it works:
            Every destroyed machine adds its reward once (point 10); the
            total is also kept apart to show how much was earned.
        """
        self._rewards += amount
        self._budget.earn(amount)

    def register_soldier(self, soldier) -> None:
        """Add a bought soldier to the registry.

        Receives:
            soldier: new Soldier.
        Returns:
            None.
        Raises:
            ValueError: if the id is already registered.
        """
        if soldier.get_id() in self._soldiers:
            raise ValueError(f"soldier {soldier.get_id()} already exists")
        self._soldiers[soldier.get_id()] = soldier

    def register_trip(self, trip) -> None:
        """Add an accepted transport.

        Receives:
            trip: new Trip.
        Returns:
            None.
        """
        self._trips[trip.get_id()] = trip

    def register_flight(self, flight) -> None:
        """Add a validated, active helicopter operation."""
        self._flights[flight.get_id()] = flight

    def register_helicopter(self, helicopter) -> None:
        """Add a purchased helicopter to the fleet."""
        if helicopter.get_id() in self._helicopters:
            raise ValueError(f"helicopter {helicopter.get_id()} already exists")
        self._helicopters[helicopter.get_id()] = helicopter

    def drop_flight(self, flight_id: str) -> None:
        """Forget a completed or cancelled flight."""
        self._flights.pop(flight_id, None)

    def drop_trip(self, trip_id: str) -> None:
        """Forget a finished transport.

        Receives:
            trip_id: id of the completed transport.
        Returns:
            None.
        """
        self._trips.pop(trip_id, None)

    def register_engineer(self, engineer) -> None:
        """Add a bought engineer.

        Receives:
            engineer: new Engineer.
        Returns:
            None.
        """
        self._engineers[engineer.get_id()] = engineer

    def next_engineer_id(self) -> str:
        """Return a new engineer id.

        Receives: nothing.
        Returns:
            str: ``engineer-<number>`` with zero padding.
        """
        self._engineer_counter += 1
        return f"engineer-{self._engineer_counter:02d}"

    def next_helicopter_id(self) -> str:
        """Return a new helicopter id."""
        self._helicopter_counter += 1
        return f"helicopter-{self._helicopter_counter:02d}"

    def register_job(self, job) -> None:
        """Add a repair in progress.

        Receives:
            job: new RepairJob.
        Returns:
            None.
        """
        self._jobs[job.get_id()] = job

    def drop_job(self, job_id: str) -> None:
        """Forget a finished repair (its crew is back at the base).

        Receives:
            job_id: id of the job.
        Returns:
            None.
        """
        self._jobs.pop(job_id, None)

    def next_job_id(self) -> str:
        """Return a new repair job id.

        Receives: nothing.
        Returns:
            str: ``repair-<number>`` with zero padding.
        """
        self._job_counter += 1
        return f"repair-{self._job_counter:02d}"

    def next_trip_id(self) -> str:
        """Return a new transport id.

        Receives: nothing.
        Returns:
            str: ``trip-<number>`` with zero padding (``trip-01``).
        """
        self._trip_counter += 1
        return f"trip-{self._trip_counter:02d}"

    def next_flight_id(self) -> str:
        """Return a new unique flight identifier."""
        self._flight_counter += 1
        return f"flight-{self._flight_counter:02d}"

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
