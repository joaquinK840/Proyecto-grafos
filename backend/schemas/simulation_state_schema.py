from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.simulacion.simulation import Simulation
    from .convoy_state_schema import ConvoyStateResponse
    from .log_entry_schema import LogEntryResponse
    from .tower_state_schema import TowerStateResponse
else:
    from core.simulacion.simulation import Simulation
    from schemas.convoy_state_schema import ConvoyStateResponse
    from schemas.log_entry_schema import LogEntryResponse
    from schemas.tower_state_schema import TowerStateResponse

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
        rewards: rewards earned by destroying machines.
        convoy: the enemy formation.
        towers: built towers with their soldiers.
        new_log: entries produced by the last advance (empty otherwise).
        recent_log: the latest entries of the whole log.
    """

    time: float
    status: str
    time_limit: float
    combat_interval: float
    alpha: float
    beta: float
    rewards: int
    convoy: ConvoyStateResponse
    towers: list[TowerStateResponse]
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
        """
        beta = simulation.get_beta()
        return cls(
            time=simulation.get_time(),
            status=simulation.get_status().value,
            time_limit=simulation.get_time_limit(),
            combat_interval=simulation.get_combat_interval(),
            alpha=simulation.get_alpha(),
            beta=beta,
            rewards=simulation.get_rewards(),
            convoy=ConvoyStateResponse.from_entity(
                simulation.get_convoy(), simulation.get_time(), simulation.get_last_decision(),
            ),
            towers=[TowerStateResponse.from_entity(tower, beta) for tower in simulation.get_towers()],
            new_log=[LogEntryResponse.from_entity(entry) for entry in new_entries],
            recent_log=[
                LogEntryResponse.from_entity(entry)
                for entry in simulation.get_log()[-RECENT_LOG_SIZE:]
            ],
        )
