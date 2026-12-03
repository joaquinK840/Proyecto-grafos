from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.simulacion.simulation import Simulation
    from .bridge_state_schema import BridgeStateResponse
    from .budget_state_schema import BudgetStateResponse
    from .convoy_state_schema import ConvoyStateResponse
    from .engineer_state_schema import EngineerStateResponse
    from .helicopter_settings_schema import HelicopterSettingsResponse
    from .log_entry_schema import LogEntryResponse
    from .repair_settings_schema import RepairSettingsResponse
    from .soldier_purchase_costs_schema import SoldierPurchaseCostsResponse
    from .soldier_roster_schema import SoldierRosterResponse
    from .tower_state_schema import TowerStateResponse
    from .trip_state_schema import TripStateResponse
    from .flight_state_schema import FlightStateResponse
    from .helicopter_state_schema import HelicopterStateResponse
else:
    from core.simulacion.simulation import Simulation
    from schemas.bridge_state_schema import BridgeStateResponse
    from schemas.budget_state_schema import BudgetStateResponse
    from schemas.convoy_state_schema import ConvoyStateResponse
    from schemas.engineer_state_schema import EngineerStateResponse
    from schemas.helicopter_settings_schema import HelicopterSettingsResponse
    from schemas.log_entry_schema import LogEntryResponse
    from schemas.repair_settings_schema import RepairSettingsResponse
    from schemas.soldier_purchase_costs_schema import SoldierPurchaseCostsResponse
    from schemas.soldier_roster_schema import SoldierRosterResponse
    from schemas.tower_state_schema import TowerStateResponse
    from schemas.trip_state_schema import TripStateResponse
    from schemas.flight_state_schema import FlightStateResponse
    from schemas.helicopter_state_schema import HelicopterStateResponse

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
        base_id: GE base, where bought soldiers appear.
        budget: available and reserved money.
        rewards: rewards earned by destroying machines.
        convoy: the enemy formation.
        towers: built towers with their soldiers and reservations.
        soldiers: every bought soldier and where it is.
        engineers: every bought engineer and its repair.
        soldier_purchase_costs: prices for soldier specialties.
        bridges: GE bridges with resistance, queue place and repair.
        repairs: reconstruction rules and missing engineers.
        trips: active ground trips (soldier transports and crew walks).
        helicopter_settings: purchase limit, price and flight configuration.
        helicopters: configured aircraft and their usage state.
        flights: active helicopter operations.
        new_log: entries produced by the last advance (empty otherwise).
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
    towers: list[TowerStateResponse]
    soldiers: list[SoldierRosterResponse]
    engineers: list[EngineerStateResponse]
    soldier_purchase_costs: SoldierPurchaseCostsResponse
    bridges: list[BridgeStateResponse]
    repairs: RepairSettingsResponse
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
            new_entries: LogEntry list produced by the last advance.
        Returns:
            SimulationStateResponse: serializable representation.
        How it works:
            Builds each part with its own schema. Lookups are prepared once:
            the trip of each soldier in transit, the job of each engineer and
            of each bridge, and the place of each bridge in the repair queue.
        """
        beta = simulation.get_beta()
        now = simulation.get_time()
        convoy_position = simulation.get_convoy().position(now)
        trips = simulation.get_trips()
        trip_of = {unit.get_id(): trip.get_id() for trip in trips for unit in trip.get_units()}
        flights = simulation.get_flights()
        flight_of = {
            soldier.get_id(): flight.get_id()
            for flight in flights
            for soldier in flight.get_passengers()
            if flight.has_soldier_in_operation(soldier.get_id())
        }
        jobs = simulation.get_jobs()
        job_of_engineer = {e.get_id(): job.get_id() for job in jobs for e in job.get_engineers()}
        job_of_bridge = {job.get_bridge().get_id(): job for job in jobs}
        queue_place = {
            bridge.get_id(): place
            for place, bridge in enumerate(simulation.get_queued_bridges(), start=1)
        }
        bridges = [edge for edge in simulation.get_elevated().get_edges() if edge.is_bridge()]
        return cls(
            time=now,
            status=simulation.get_status().value,
            time_limit=simulation.get_time_limit(),
            combat_interval=simulation.get_combat_interval(),
            alpha=simulation.get_alpha(),
            beta=beta,
            base_id=simulation.get_elevated().get_base().get_id(),
            budget=BudgetStateResponse.from_entity(simulation.get_budget()),
            rewards=simulation.get_rewards(),
            convoy=ConvoyStateResponse.from_entity(
                simulation.get_convoy(), now, simulation.get_last_decision(),
            ),
            towers=[
                TowerStateResponse.from_entity(tower, beta, now, convoy_position)
                for tower in simulation.get_towers()
            ],
            soldiers=[
                SoldierRosterResponse.from_entity(
                    soldier, trip_of.get(soldier.get_id()), flight_of.get(soldier.get_id()),
                )
                for soldier in simulation.get_soldiers()
            ],
            engineers=[
                EngineerStateResponse.from_entity(engineer, job_of_engineer.get(engineer.get_id()))
                for engineer in simulation.get_engineers()
            ],
            soldier_purchase_costs=SoldierPurchaseCostsResponse.from_entity(
                simulation.get_soldier_purchase_costs(),
            ),
            bridges=[
                BridgeStateResponse.from_entity(
                    bridge,
                    queue_place.get(bridge.get_id()),
                    job_of_bridge.get(bridge.get_id()),
                    _crew_trip(simulation, job_of_bridge.get(bridge.get_id())),
                )
                for bridge in bridges
            ],
            repairs=RepairSettingsResponse.from_entity(simulation),
            helicopter_settings=HelicopterSettingsResponse.from_entity(
                simulation.get_helicopter_settings(),
            ),
            trips=[TripStateResponse.from_entity(trip, now) for trip in trips],
            helicopters=[
                HelicopterStateResponse.from_entity(helicopter, now)
                for helicopter in simulation.get_helicopters()
            ],
            flights=[FlightStateResponse.from_entity(flight, now) for flight in flights],
            new_log=[LogEntryResponse.from_entity(entry) for entry in new_entries],
            recent_log=[
                LogEntryResponse.from_entity(entry)
                for entry in simulation.get_log()[-RECENT_LOG_SIZE:]
            ],
        )


def _crew_trip(simulation: Simulation, job):
    """Return the walk in progress of a repair crew.

    Receives:
        simulation: current Simulation.
        job: RepairJob, or None.
    Returns:
        Optional[Trip]: the crew trip, or None when there is no job or the
        crew is working.
    """
    if job is None or job.get_trip_id() is None:
        return None
    return simulation.find_trip(job.get_trip_id())
