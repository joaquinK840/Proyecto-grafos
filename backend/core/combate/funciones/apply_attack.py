if __package__.startswith("backend."):
    from ..attack_event import AttackEvent
else:
    from core.combate.attack_event import AttackEvent


def apply_attack(tower, soldier, targets: list, now: float) -> AttackEvent:
    """Apply one soldier's attack to its targets.

    Receives:
        tower: tower of the soldier.
        soldier: attacking Soldier.
        targets: machines to hit, in order.
        now: time of the attack.
    Returns:
        AttackEvent: record of the attack.
    How it works:
        Each target receives the soldier damage; the machines destroyed by
        this hit and their rewards are collected (a machine pays only the
        hit that destroys it), then the soldier's cooldown is started.
        O(t) for t targets.
    """
    damage = soldier.get_stats().damage
    killed = []
    reward = 0
    for unit in targets:
        gained = unit.receive_damage(damage)
        if not unit.is_alive():
            killed.append(unit.get_id())
            reward += gained
    soldier.register_attack(now)
    return AttackEvent(
        time=now,
        tower_id=tower.get_id(),
        soldier_id=soldier.get_id(),
        soldier_type=soldier.get_type(),
        target_ids=tuple(unit.get_id() for unit in targets),
        damage=damage,
        killed_ids=tuple(killed),
        reward=reward,
    )
