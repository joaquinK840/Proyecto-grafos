from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.reparacion.repair_board import RepairBoard
else:
    from core.reparacion.repair_board import RepairBoard


class RepairBoardResponse(BaseModel):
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
    def from_entity(cls, board: RepairBoard) -> "RepairBoardResponse":
        """Build the response from the repair board.

        Receives:
            board: RepairBoard of the confrontation.
        Returns:
            RepairBoardResponse: serializable representation (the counts
            come from the board queries, not computed here).
        """
        settings = board.get_settings()
        return cls(
            rebuild_time=settings.rebuild_time,
            crew_size=settings.crew_size,
            engineer_cost=settings.engineer_cost,
            engineers_at_base=len(board.idle_engineers()),
            engineers_missing=board.missing_engineers(),
        )
