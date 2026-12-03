from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.reparacion.funciones.missing_engineers import missing_engineers
    from ..core.simulacion.simulation import Simulation
else:
    from core.reparacion.funciones.missing_engineers import missing_engineers
    from core.simulacion.simulation import Simulation


class RepairSettingsResponse(BaseModel):
    """API representation of the reconstruction rules and their situation.

    Attributes:
        rebuild_time: seconds of work once a crew is at a bridge.
        crew_size: N engineers each repair needs.
        engineer_cost: price of one engineer.
        engineers_at_base: engineers waiting for the next repair.
        engineers_missing: engineers still to buy so the next queued bridge
            can be repaired (0 when nothing waits).
    """

    rebuild_time: float
    crew_size: int
    engineer_cost: int
    engineers_at_base: int
    engineers_missing: int

    @classmethod
    def from_entity(cls, simulation: Simulation) -> "RepairSettingsResponse":
        """Build the response from the confrontation.

        Receives:
            simulation: current Simulation.
        Returns:
            RepairSettingsResponse: serializable representation.
        """
        settings = simulation.get_repair_settings()
        at_base = sum(1 for engineer in simulation.get_engineers() if engineer.is_available())
        return cls(
            rebuild_time=settings.rebuild_time,
            crew_size=settings.crew_size,
            engineer_cost=settings.engineer_cost,
            engineers_at_base=at_base,
            engineers_missing=missing_engineers(
                len(simulation.get_queued_bridges()), at_base, settings.crew_size,
            ),
        )
