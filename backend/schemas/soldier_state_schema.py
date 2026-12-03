from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.combate.funciones.effective_range import effective_range
    from ..core.combate.funciones.is_in_range import is_in_range
    from ..core.tropa.soldier import Soldier
else:
    from core.combate.funciones.effective_range import effective_range
    from core.combate.funciones.is_in_range import is_in_range
    from core.tropa.soldier import Soldier


class SoldierStateResponse(BaseModel):
    """API representation of a stationed soldier.

    Attributes:
        id: soldier identifier.
        type: infantry, sniper or artillery.
        damage: damage per attack.
        attack_frequency: attacks per second (table of point 5).
        attack_period: seconds between two attacks (1 / attack_frequency).
        effective_range: R_ef = R_base · (1 + β · z) in its tower.
        next_attack_at: earliest time of its next attack (None before the
            first attack).
        ready_in: seconds left until it may fire again (0 when ready).
        in_range: whether the convoy is within its effective range now.
    """

    id: str
    type: str
    damage: float
    attack_frequency: float
    attack_period: float
    effective_range: float
    next_attack_at: Optional[float]
    ready_in: float
    in_range: bool

    @classmethod
    def from_entity(cls, soldier: Soldier, tower_height: float, beta: float, now: float,
                    tower_position: tuple, target_position: tuple) -> "SoldierStateResponse":
        """Build the response from a core soldier.

        Receives:
            soldier: stationed Soldier.
            tower_height: z of its tower.
            beta: β of the scenario.
            now: current logical time.
            tower_position: (x, y) of its tower.
            target_position: (x, y) of the convoy at ``now``.
        Returns:
            SoldierStateResponse: serializable representation.
        How it works:
            The range check reuses the combat functions (``effective_range``
            and ``is_in_range``), so the interface shows exactly what the
            combat would decide, without repeating the rule.
        """
        stats = soldier.get_stats()
        reach = effective_range(stats.base_range, tower_height, beta)
        next_attack_at = soldier.get_next_attack_at()
        return cls(
            id=soldier.get_id(),
            type=soldier.get_type().value,
            damage=stats.damage,
            attack_frequency=stats.attack_frequency,
            attack_period=stats.attack_period,
            effective_range=reach,
            next_attack_at=next_attack_at,
            ready_in=0.0 if next_attack_at is None else max(0.0, next_attack_at - now),
            in_range=is_in_range(tower_position, target_position, reach),
        )
