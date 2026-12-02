from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.combate.funciones.effective_range import effective_range
    from ..core.tropa.soldier import Soldier
else:
    from core.combate.funciones.effective_range import effective_range
    from core.tropa.soldier import Soldier


class SoldierStateResponse(BaseModel):
    """API representation of a stationed soldier.

    Attributes:
        id: soldier identifier.
        type: infantry, sniper or artillery.
        damage: damage per attack.
        attack_frequency: attacks per second.
        effective_range: R_ef = R_base · (1 + β · z) in its tower.
        next_attack_at: earliest time of its next attack (None before the
            first attack).
    """

    id: str
    type: str
    damage: float
    attack_frequency: float
    effective_range: float
    next_attack_at: Optional[float]

    @classmethod
    def from_entity(cls, soldier: Soldier, tower_height: float, beta: float) -> "SoldierStateResponse":
        """Build the response from a core soldier.

        Receives:
            soldier: stationed Soldier.
            tower_height: z of its tower.
            beta: β of the scenario.
        Returns:
            SoldierStateResponse: serializable representation.
        """
        stats = soldier.get_stats()
        return cls(
            id=soldier.get_id(),
            type=soldier.get_type().value,
            damage=stats.damage,
            attack_frequency=stats.attack_frequency,
            effective_range=effective_range(stats.base_range, tower_height, beta),
            next_attack_at=soldier.get_next_attack_at(),
        )
