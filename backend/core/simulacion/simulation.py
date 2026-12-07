if __package__.startswith("backend."):
    from .combat_schedule import CombatSchedule
    from .id_sequence import IdSequence
    from .logical_clock import LogicalClock
    from .simulation_errors import SimulationStateError
    from .simulation_log import SimulationLog
    from .simulation_status import SimulationStatus
    from ..arista.GE.travel_mode import TravelMode
    from ..estructurasAux.registry.registry import Registry
    from ..helicoptero.fleet import Fleet
    from ..helicoptero.helicopter_settings import HelicopterSettings
    from ..oleada.funciones.build_wave_convoy import build_wave_convoy
    from ..oleada.wave_rules import WaveRules
    from ..reparacion.repair_board import RepairBoard
    from ..reparacion.repair_settings import RepairSettings
    from ..torre.tower_settings import TowerSettings
    from ..tropa.soldier_purchase_costs import SoldierPurchaseCosts
    from ..tropa.soldier_type import SoldierType
    from .funciones.build_tower import build_tower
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
    from core.simulacion.combat_schedule import CombatSchedule
    from core.simulacion.id_sequence import IdSequence
    from core.simulacion.logical_clock import LogicalClock
    from core.simulacion.simulation_errors import SimulationStateError
    from core.simulacion.simulation_log import SimulationLog
    from core.simulacion.simulation_status import SimulationStatus
    from core.arista.GE.travel_mode import TravelMode
    from core.estructurasAux.registry.registry import Registry
    from core.helicoptero.fleet import Fleet
    from core.helicoptero.helicopter_settings import HelicopterSettings
    from core.oleada.funciones.build_wave_convoy import build_wave_convoy
    from core.oleada.wave_rules import WaveRules
    from core.reparacion.repair_board import RepairBoard
    from core.reparacion.repair_settings import RepairSettings
    from core.torre.tower_settings import TowerSettings
    from core.tropa.soldier_purchase_costs import SoldierPurchaseCosts
    from core.tropa.soldier_type import SoldierType
    from core.simulacion.funciones.build_tower import build_tower
    from core.simulacion.funciones.recruit_helicopter import recruit_helicopter
    from core.simulacion.funciones.recruit_engineer import recruit_engineer
    from core.simulacion.funciones.recruit_soldier import recruit_soldier
    from core.simulacion.funciones.order_transport import order_transport
    from core.simulacion.funciones.order_flight import order_flight
    from core.simulacion.funciones.retry_stalled_trips import retry_stalled_trips
    from core.simulacion.funciones.start_simulation import start_simulation
    from core.simulacion.funciones.advance_simulation import advance_simulation
    from utils.number_validator import validate_non_negative, validate_positive

# States where the player can still buy units and give orders.
_EDITABLE = (SimulationStatus.SETUP, SimulationStatus.RUNNING)


class Simulation:
    """One confrontation driven by the logical clock (point 11).

    It owns the world (maze, its own copy of GE, the towers built by the
    player and the current enemy wave), the clock and the state of the game, the scenario coefficients
    and the confrontation log, and it composes one collaborator per concern
    instead of holding their data itself:
        - ``Budget``: available, reserved and earned money;
        - soldiers and ground trips: one ``Registry`` each;
        - ``RepairBoard``: engineers, repair queue and repair jobs;
        - ``Fleet``: helicopters and flights;
        - ``IdSequence``: ids of everything created during the game;
        - ``CombatSchedule``: times of the combat updates;
        - ``SimulationLog``: what happened and why.
    Every operation is delegated to ``simulacion/funciones``.
    """

    def __init__(self, maze, elevated, budget, alpha: float, beta: float,
                 combat_interval: float, time_limit: float, repairs: RepairSettings,
                 helicopter_settings: HelicopterSettings, soldier_costs: SoldierPurchaseCosts,
                 tower_settings: TowerSettings, wave_rules: WaveRules,
                 suggested_tower_ids: list):
        """Create a confrontation in SETUP state (clock stopped at 0).

        Receives:
            maze: GraphGM where the convoy moves.
            elevated: GraphGE of this confrontation (it has the base).
            budget: Budget with the initial amount of the scenario.
            alpha: α >= 0 of the danger weight.
            beta: β >= 0 of the effective range.
            combat_interval: seconds between combat updates (> 0).
            time_limit: seconds until victory by resistance (> 0).
            repairs: RepairSettings (rebuild time, crew size, engineer cost).
            helicopter_settings: HelicopterSettings of the fleet.
            soldier_costs: SoldierPurchaseCosts of each specialty.
            tower_settings: TowerSettings (cost and limit K of the towers).
            wave_rules: WaveRules of the enemy waves.
            suggested_tower_ids: positions proposed by the tower plan of
                point 4 (only a suggestion: no tower is built for free).
        Returns:
            None.
        How it works:
            The confrontation starts without towers and with wave 1
            already at the maze entry, so the player sees what is coming.
        Raises:
            TypeError / ValueError: if a coefficient is out of its domain.
        """
        self._maze = maze
        self._elevated = elevated
        self._towers = []
        self._tower_settings = tower_settings
        self._suggested_tower_ids = list(suggested_tower_ids)
        self._wave_rules = wave_rules
        self._convoy = build_wave_convoy(wave_rules, 1, maze.get_entry())
        self._budget = budget
        self._alpha = validate_non_negative(alpha, "alpha")
        self._beta = validate_non_negative(beta, "beta")
        self._time_limit = validate_positive(time_limit, "time_limit")
        self._soldier_costs = soldier_costs
        self._clock = LogicalClock()
        self._combat = CombatSchedule(combat_interval)
        self._status = SimulationStatus.SETUP
        self._log = SimulationLog()
        self._ids = IdSequence()
        self._soldiers = Registry("soldier")
        self._trips = Registry("trip")
        self._repairs = RepairBoard(repairs)
        self._fleet = Fleet(helicopter_settings)
        self._last_decision = None

    # ----- world -----

    def get_maze(self):
        """Return the maze GM.

        Receives: nothing.
        Returns:
            GraphGM: the maze.
        """
        return self._maze

    def get_elevated(self):
        """Return the elevated graph GE of this confrontation.

        Receives: nothing.
        Returns:
            GraphGE: positions, paths and bridges of the soldiers.
        """
        return self._elevated

    def get_base(self):
        """Return the GE base, where every bought unit appears.

        Receives: nothing.
        Returns:
            VertexGE: the base.
        """
        return self._elevated.get_base()

    def get_towers(self) -> list:
        """Return the built towers.

        Receives: nothing.
        Returns:
            list[Tower]: in building order.
        """
        return list(self._towers)

    def find_tower(self, tower_id: str):
        """Return a built tower by id.

        Receives:
            tower_id: id of its GE position.
        Returns:
            Optional[Tower]: the tower, or None if it is not a built tower.
        """
        return next((tower for tower in self._towers if tower.get_id() == tower_id), None)

    def add_tower(self, tower) -> None:
        """Store a newly built tower (used by ``funciones.build_tower``).

        Receives:
            tower: Tower on a position of this confrontation's GE.
        Returns:
            None.
        """
        self._towers.append(tower)

    def get_suggested_tower_ids(self) -> list:
        """Return the positions suggested by the tower plan of point 4.

        Receives: nothing.
        Returns:
            list[str]: GE ids in the order the plan chose them.
        """
        return list(self._suggested_tower_ids)

    def get_convoy(self):
        """Return the current enemy wave.

        Receives: nothing.
        Returns:
            Convoy: the formation of the current wave.
        """
        return self._convoy

    def set_convoy(self, convoy) -> None:
        """Replace the destroyed wave (used by ``funciones.spawn_wave``).

        Receives:
            convoy: Convoy of the next wave at the maze entry.
        Returns:
            None.
        """
        self._convoy = convoy

    # ----- rules of the scenario -----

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

    def get_time_limit(self) -> float:
        """Return the seconds until victory by resistance.

        Receives: nothing.
        Returns:
            float: time limit.
        """
        return self._time_limit

    def get_tower_settings(self) -> TowerSettings:
        """Return the cost and limit K of the towers.

        Receives: nothing.
        Returns:
            TowerSettings: rules to build towers.
        """
        return self._tower_settings

    def get_wave_rules(self) -> WaveRules:
        """Return how the enemy waves grow.

        Receives: nothing.
        Returns:
            WaveRules: rules of the scenario.
        """
        return self._wave_rules

    def get_soldier_costs(self) -> SoldierPurchaseCosts:
        """Return the purchase price of each specialty.

        Receives: nothing.
        Returns:
            SoldierPurchaseCosts: prices of the scenario.
        """
        return self._soldier_costs

    # ----- collaborators -----

    def get_budget(self):
        """Return the money of the confrontation.

        Receives: nothing.
        Returns:
            Budget: available, reserved and earned money.
        """
        return self._budget

    def get_soldiers(self) -> Registry:
        """Return every bought soldier.

        Receives: nothing.
        Returns:
            Registry: soldiers by id, in purchase order.
        """
        return self._soldiers

    def get_trips(self) -> Registry:
        """Return the ground trips that have not finished.

        Receives: nothing.
        Returns:
            Registry: Trip by id (transports and repair crew walks).
        """
        return self._trips

    def get_repairs(self) -> RepairBoard:
        """Return engineers, repair queue and repair jobs.

        Receives: nothing.
        Returns:
            RepairBoard: everything about rebuilding bridges.
        """
        return self._repairs

    def get_fleet(self) -> Fleet:
        """Return the helicopters and their flights.

        Receives: nothing.
        Returns:
            Fleet: the fleet.
        """
        return self._fleet

    def get_ids(self) -> IdSequence:
        """Return the generator of ids of this confrontation.

        Receives: nothing.
        Returns:
            IdSequence: ids per prefix.
        """
        return self._ids

    def get_combat_schedule(self) -> CombatSchedule:
        """Return the times of the combat updates.

        Receives: nothing.
        Returns:
            CombatSchedule: interval and next update.
        """
        return self._combat

    def get_log(self) -> SimulationLog:
        """Return the confrontation log.

        Receives: nothing.
        Returns:
            SimulationLog: entries in chronological order.
        """
        return self._log

    # ----- clock and state -----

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

    def set_status(self, status: SimulationStatus) -> None:
        """Change the state (used by ``simulacion/funciones``).

        Receives:
            status: new state.
        Returns:
            None.
        """
        self._status = status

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

    def require_editable(self) -> None:
        """Fail unless the player can still buy and give orders.

        Receives: nothing.
        Returns:
            None.
        Raises:
            SimulationStateError: if the confrontation already ended.
        """
        self.require_status(*_EDITABLE)

    def get_last_decision(self):
        """Return the last navigation decision of the convoy.

        Receives: nothing.
        Returns:
            Optional[NavigationDecision]: None before the first decision of
            the current wave.
        """
        return self._last_decision

    def set_last_decision(self, decision) -> None:
        """Remember the last navigation decision of the convoy.

        Receives:
            decision: NavigationDecision, or None when a new wave starts.
        Returns:
            None.
        """
        self._last_decision = decision

    # ----- operations (delegated to funciones/) -----

    def build_tower(self, vertex_id: str):
        """Build a tower on a GE candidate chosen by the player.

        Receives:
            vertex_id: position of the tower.
        Returns:
            Tower: the new tower.
        How it works:
            Delegates to ``funciones.build_tower``.
        """
        return build_tower(self, vertex_id)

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
        """Buy a helicopter, which appears at the base.

        Receives: nothing.
        Returns:
            Helicopter: the new aircraft.
        How it works:
            Delegates to ``funciones.recruit_helicopter``.
        """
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
        """Authorize a helicopter operation (pickup, distribution and return).

        Receives:
            helicopter_id: aircraft to use.
            origin_id: pickup position.
            destination_id: tower chosen for the soldiers.
            soldier_ids: soldiers to carry (1 to 4).
        Returns:
            Flight: the authorized operation.
        How it works:
            Delegates to ``funciones.order_flight``.
        """
        return order_flight(self, helicopter_id, origin_id, destination_id, soldier_ids)

    def retry_stalled_trips(self) -> list:
        """Retry the trips stopped without a route.

        Receives: nothing.
        Returns:
            list[Trip]: trips that found a route again.
        How it works:
            Delegates to ``funciones.retry_stalled_trips`` (the bridge
            reconstruction calls it on every connectivity change; also used
            by the tests to simulate a change).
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
