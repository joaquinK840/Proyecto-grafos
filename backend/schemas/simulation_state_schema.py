from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.oleada.funciones.wave_composition import wave_composition
    from ..core.simulacion.simulation import Simulation
    from ..core.traslado.funciones.find_trip_of_unit import find_trip_of_unit
    from .bridge_state_schema import BridgeStateResponse
    from .budget_state_schema import BudgetStateResponse
    from .convoy_state_schema import ConvoyStateResponse
    from .engineer_state_schema import EngineerStateResponse
    from .flight_state_schema import FlightStateResponse
    from .helicopter_settings_schema import HelicopterSettingsResponse
    from .helicopter_state_schema import HelicopterStateResponse
    from .log_entry_schema import LogEntryResponse
    from .repair_board_schema import RepairBoardResponse
    from .soldier_purchase_costs_schema import SoldierPurchaseCostsResponse
    from .soldier_roster_schema import SoldierRosterResponse
    from .tower_settings_schema import TowerSettingsResponse
    from .tower_state_schema import TowerStateResponse
    from .trip_state_schema import TripStateResponse
else:
    from core.oleada.funciones.wave_composition import wave_composition
    from core.simulacion.simulation import Simulation
    from core.traslado.funciones.find_trip_of_unit import find_trip_of_unit
    from schemas.bridge_state_schema import BridgeStateResponse
    from schemas.budget_state_schema import BudgetStateResponse
    from schemas.convoy_state_schema import ConvoyStateResponse
    from schemas.engineer_state_schema import EngineerStateResponse
    from schemas.flight_state_schema import FlightStateResponse
    from schemas.helicopter_settings_schema import HelicopterSettingsResponse
    from schemas.helicopter_state_schema import HelicopterStateResponse
    from schemas.log_entry_schema import LogEntryResponse
    from schemas.repair_board_schema import RepairBoardResponse
    from schemas.soldier_purchase_costs_schema import SoldierPurchaseCostsResponse
    from schemas.soldier_roster_schema import SoldierRosterResponse
    from schemas.tower_settings_schema import TowerSettingsResponse
    from schemas.tower_state_schema import TowerStateResponse
    from schemas.trip_state_schema import TripStateResponse

# How many of the latest log entries are returned with every state.
RECENT_LOG_SIZE = 100


class SimulationStateResponse(BaseModel):
    """API representation of the whole confrontation at the current time.

    Attributes:
        time: current logical time.
        status: setup, running or the final result.
        time_limit: seconds until victory by resistance.
        combat_interval: seconds between combat updates.
        alpha / beta: coefficients of the scenario.
        base_id: GE base, where bought units appear.
        budget: available and reserved money.
        rewards: rewards earned by destroying machines.
        convoy: the current enemy wave (and what the next one brings).
        waves_defeated: waves completely destroyed so far.
        towers: towers built by the player, with soldiers and reservations.
        tower_settings: cost and limit K of the towers.
        suggested_tower_ids: positions proposed by the tower plan (point 4).
        soldiers: every bought soldier and where it is.
        engineers: every bought engineer and its repair.
        soldier_purchase_costs: prices for soldier specialties.
        bridges: GE bridges with resistance, queue place and repair.
        repairs: reconstruction rules and missing engineers.
        helicopter_settings: purchase limit, price and flight configuration.
        trips: active ground trips (soldier transports and crew walks).
        helicopters: bought aircraft and their usage state.
        flights: active helicopter operations.
        new_log: entries produced by the last action (empty otherwise).
        recent_log: the latest entries of the whole log.
    """

    time: float
    status: str
    time_limit: float
    combat_interval: float
    alpha: float
    beta: float
    base_id: str
    budget: BudgetStateResponse
    rewards: int
    convoy: ConvoyStateResponse
    waves_defeated: int
    towers: list[TowerStateResponse]
    tower_settings: TowerSettingsResponse
    suggested_tower_ids: list[str]
    soldiers: list[SoldierRosterResponse]
    engineers: list[EngineerStateResponse]
    soldier_purchase_costs: SoldierPurchaseCostsResponse
    bridges: list[BridgeStateResponse]
    repairs: RepairBoardResponse
    helicopter_settings: HelicopterSettingsResponse
    trips: list[TripStateResponse]
    helicopters: list[HelicopterStateResponse]
    flights: list[FlightStateResponse]
    new_log: list[LogEntryResponse]
    recent_log: list[LogEntryResponse]

    @classmethod
    def from_entity(cls, simulation: Simulation, new_entries: list = ()) -> "SimulationStateResponse":
        """Build the response from the core simulation.

        Receives:
            simulation: current confrontation.
            new_entries: LogEntry list produced by the last action.
        Returns:
            SimulationStateResponse: serializable representation.
        How it works:
            Builds each part with its own schema. Every relation it shows
            (trip or flight of a soldier, job of an engineer or a bridge,
            place in the repair queue) comes from a core query, so this
            schema only copies values.
        """
        beta = simulation.get_beta()
        now = simulation.get_time()
        convoy = simulation.get_convoy()
        convoy_position = convoy.position(now)
        trips = simulation.get_trips()
        repairs = simulation.get_repairs()
        fleet = simulation.get_fleet()
        return cls(
            time=now,
            status=simulation.get_status().value,
            time_limit=simulation.get_time_limit(),
            combat_interval=simulation.get_combat_schedule().get_interval(),
            alpha=simulation.get_alpha(),
            beta=beta,
            base_id=simulation.get_base().get_id(),
            budget=BudgetStateResponse.from_entity(simulation.get_budget()),
            rewards=simulation.get_budget().get_earned(),
            convoy=ConvoyStateResponse.from_entity(
                convoy, now, simulation.get_last_decision(),
                wave_composition(simulation.get_wave_rules(), convoy.get_wave() + 1),
            ),
            waves_defeated=convoy.get_wave() - 1,
            towers=[
                TowerStateResponse.from_entity(tower, beta, now, convoy_position)
                for tower in simulation.get_towers()
            ],
            tower_settings=TowerSettingsResponse.from_entity(simulation.get_tower_settings()),
            suggested_tower_ids=simulation.get_suggested_tower_ids(),
            soldiers=[
                SoldierRosterResponse.from_entity(
                    soldier,
                    _id_of(find_trip_of_unit(trips, soldier.get_id())),
                    _id_of(fleet.flight_for_soldier(soldier.get_id())),
                )
                for soldier in simulation.get_soldiers()
            ],
            engineers=[
                EngineerStateResponse.from_entity(
                    engineer, _id_of(repairs.job_for_engineer(engineer.get_id())),
                )
                for engineer in repairs.get_engineers()
            ],
            soldier_purchase_costs=SoldierPurchaseCostsResponse.from_entity(
                simulation.get_soldier_costs(),
            ),
            bridges=[
                BridgeStateResponse.from_entity(
                    bridge,
                    repairs.queue_position(bridge.get_id()),
                    repairs.job_for_bridge(bridge.get_id()),
                    _crew_trip(trips, repairs.job_for_bridge(bridge.get_id())),
                )
                for bridge in simulation.get_elevated().get_edges() if bridge.is_bridge()
            ],
            repairs=RepairBoardResponse.from_entity(repairs),
            helicopter_settings=HelicopterSettingsResponse.from_entity(fleet.get_settings()),
            trips=[TripStateResponse.from_entity(trip, now) for trip in trips],
            helicopters=[
                HelicopterStateResponse.from_entity(helicopter, now)
                for helicopter in fleet.get_helicopters()
            ],
            flights=[FlightStateResponse.from_entity(flight, now) for flight in fleet.get_flights()],
            new_log=[LogEntryResponse.from_entity(entry) for entry in new_entries],
            recent_log=[
                LogEntryResponse.from_entity(entry)
                for entry in simulation.get_log()[-RECENT_LOG_SIZE:]
            ],
        )


def _id_of(entity) -> Optional[str]:
    """Return the id of an optional entity.

    Receives:
        entity: anything with ``get_id()``, or None.
    Returns:
        Optional[str]: its id, or None.
    """
    return None if entity is None else entity.get_id()


def _crew_trip(trips, job):
    """Return the walk in progress of a repair crew.

    Receives:
        trips: Registry of active trips.
        job: RepairJob, or None.
    Returns:
        Optional[Trip]: the crew trip, or None when there is no job or the
        crew is working.
    """
    if job is None or job.get_trip_id() is None:
        return None
    return trips.find(job.get_trip_id())
