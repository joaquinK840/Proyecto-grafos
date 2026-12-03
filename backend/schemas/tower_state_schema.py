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
        reservations: ids of the soldiers on their way (confirmed places).
        soldiers: stationed soldiers with their range, cooldown and whether
            the convoy is within reach.
    """

    id: str
    x: float
    y: float
    height: float
    free_capacity: int
    reservations: list[str]
    soldiers: list[SoldierStateResponse]

    @classmethod
    def from_entity(cls, tower: Tower, beta: float, now: float,
                    target_position: tuple) -> "TowerStateResponse":
        """Build the response from a core tower.

        Receives:
            tower: Tower.
            beta: β of the scenario (for the soldiers' effective range).
            now: current logical time (for the cooldowns).
            target_position: (x, y) of the convoy at ``now``.
        Returns:
            TowerStateResponse: serializable representation.
        """
        position = tower.get_position()
        return cls(
            id=tower.get_id(),
            x=position[0],
            y=position[1],
            height=tower.get_height(),
            free_capacity=tower.free_capacity(),
            reservations=tower.get_reservations(),
            soldiers=[
                SoldierStateResponse.from_entity(
                    soldier, tower.get_height(), beta, now, position, target_position,
                )
                for soldier in tower.get_occupants()
            ],
        )
