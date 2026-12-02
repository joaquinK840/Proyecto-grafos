from dataclasses import dataclass


@dataclass(frozen=True)
class AttackEvent:
    """Immutable record of one attack, used to explain what happened.

    Attributes:
        time: logical clock time of the attack.
        tower_id: tower where the soldier was.
        soldier_id: soldier that attacked.
        soldier_type: specialty of the soldier (SoldierType).
        target_ids: machines hit, in the order they were hit.
        damage: damage applied to each target.
        killed_ids: machines destroyed by this attack.
        reward: budget earned by this attack (sum of the destroyed rewards).
    """

    time: float
    tower_id: str
    soldier_id: str
    soldier_type: object
    target_ids: tuple
    damage: float
    killed_ids: tuple
    reward: int
