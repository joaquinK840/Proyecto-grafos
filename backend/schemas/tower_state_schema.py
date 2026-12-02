from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.torre.tower import Tower
    from .soldier_state_schema import SoldierStateResponse
else:
    from core.torre.tower import Tower
    from schemas.soldier_state_schema import SoldierStateResponse


class TowerStateResponse(BaseModel):
    """API representation of a built tower during the confrontation.

    Attributes:
        id: id of its GE position.
        x, y: coordinates.
        height: tower height z.
        free_capacity: places left (3 - occupants - reservations).
        soldiers: stationed soldiers with their effective range.
    """

    id: str
    x: float
    y: float
    height: float
    free_capacity: int
    soldiers: list[SoldierStateResponse]

    @classmethod
    def from_entity(cls, tower: Tower, beta: float) -> "TowerStateResponse":
        """Build the response from a core tower.

        Receives:
            tower: Tower.
            beta: β of the scenario (for the soldiers' effective range).
        Returns:
            TowerStateResponse: serializable representation.
        """
        x, y = tower.get_position()
        return cls(
            id=tower.get_id(),
            x=x,
            y=y,
            height=tower.get_height(),
            free_capacity=tower.free_capacity(),
            soldiers=[
                SoldierStateResponse.from_entity(soldier, tower.get_height(), beta)
                for soldier in tower.get_occupants()
            ],
        )
