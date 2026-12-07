from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.combate.funciones.soldier_reach import soldier_reach
    from ..core.combate.funciones.soldier_reaches import soldier_reaches
    from ..core.torre.tower import Tower
    from ..core.tropa.soldier import Soldier
else:
    from core.combate.funciones.soldier_reach import soldier_reach
    from core.combate.funciones.soldier_reaches import soldier_reaches
    from core.torre.tower import Tower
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
    def from_entity(cls, soldier: Soldier, tower: Tower, beta: float, now: float,
                    target_position: tuple) -> "SoldierStateResponse":
        """Build the response from a core soldier.

        Receives:
            soldier: stationed Soldier.
            tower: its Tower.
            beta: β of the scenario.
            now: current logical time.
            target_position: (x, y) of the convoy at ``now``.
        Returns:
            SoldierStateResponse: serializable representation.
        How it works:
            Only copies values: the range comes from the combat rule
            (``soldier_reach`` / ``soldier_reaches``) and the cooldown from
            ``Soldier.cooldown_left``, so the interface shows exactly what
            the combat decides.
        """
        stats = soldier.get_stats()
        return cls(
            id=soldier.get_id(),
            type=soldier.get_type().value,
            damage=stats.damage,
            attack_frequency=stats.attack_frequency,
            attack_period=stats.attack_period,
            effective_range=soldier_reach(tower, soldier, beta),
            next_attack_at=soldier.get_next_attack_at(),
            ready_in=soldier.cooldown_left(now),
            in_range=soldier_reaches(tower, soldier, target_position, beta),
        )
