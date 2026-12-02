from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.convoy.enemy_unit import EnemyUnit
else:
    from core.convoy.enemy_unit import EnemyUnit


class EnemyUnitStateResponse(BaseModel):
    """API representation of one machine of the convoy.

    Attributes:
        id: machine identifier.
        type: tank, truck or robot.
        resistance: current HP.
        max_resistance: HP at the start.
        reward: reward paid once when destroyed.
        alive: whether it is still operative.
    """

    id: str
    type: str
    resistance: float
    max_resistance: int
    reward: int
    alive: bool

    @classmethod
    def from_entity(cls, unit: EnemyUnit) -> "EnemyUnitStateResponse":
        """Build the response from a core machine.

        Receives:
            unit: EnemyUnit.
        Returns:
            EnemyUnitStateResponse: serializable representation.
        """
        stats = unit.get_stats()
        return cls(
            id=unit.get_id(),
            type=unit.get_type().value,
            resistance=unit.get_resistance(),
            max_resistance=stats.max_resistance,
            reward=stats.reward,
            alive=unit.is_alive(),
        )
