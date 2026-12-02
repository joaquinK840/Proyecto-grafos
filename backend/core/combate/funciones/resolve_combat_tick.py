if __package__.startswith("backend."):
    from ..attack_event import AttackEvent
    from ..combat_report import CombatReport
    from .effective_range import effective_range
    from .is_in_range import is_in_range
    from .select_targets import select_targets
else:
    from core.combate.attack_event import AttackEvent
    from core.combate.combat_report import CombatReport
    from core.combate.funciones.effective_range import effective_range
    from core.combate.funciones.is_in_range import is_in_range
    from core.combate.funciones.select_targets import select_targets


def resolve_combat_tick(towers, enemies, target_position: tuple, now: float,
                        beta: float) -> CombatReport:
    """Resolve one combat update of the logical clock (point 5).

    Receives:
        towers: built Tower objects (their occupants are the attackers).
        enemies: every EnemyUnit of the convoy (alive or not).
        target_position: (x, y) shared by the whole formation at ``now``.
        now: time of the update.
        beta: β of the scenario, for the effective range.
    Returns:
        CombatReport: every attack in the order it happened, with the
        destroyed machines and the rewards earned.
    How it works:
        1. Deterministic order: towers by id and, inside each tower, its
           soldiers by id.
        2. A soldier attacks only if ``can_attack(now)`` (in a tower, after
           its arrival instant, cooldown elapsed) and the convoy is within
           R_ef = R_base · (1 + β · z) of its tower.
        3. Targets are chosen among the machines alive AT THAT MOMENT
           (weakest one for infantry/sniper, all for artillery), so a
           machine destroyed by a previous soldier is never attacked again
           and its reward is collected only once.
        4. The attack is applied, the soldier's cooldown starts (next attack
           at now + 1/f) and an AttackEvent is recorded.
        5. When no machine is left alive the update stops.
        A soldier out of range keeps its cooldown: it fires as soon as the
        convoy enters its range.
    """
    events = []
    for tower in sorted(towers, key=lambda item: item.get_id()):
        for soldier in sorted(tower.get_occupants(), key=lambda item: item.get_id()):
            alive = [unit for unit in enemies if unit.is_alive()]
            if not alive:
                return CombatReport(now, events)
            if not soldier.can_attack(now):
                continue
            stats = soldier.get_stats()
            reach = effective_range(stats.base_range, tower.get_height(), beta)
            if not is_in_range(tower.get_position(), target_position, reach):
                continue
            events.append(_attack(tower, soldier, select_targets(stats.targeting, alive), now))
    return CombatReport(now, events)


def _attack(tower, soldier, targets: list, now: float) -> AttackEvent:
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
        this hit and their rewards are collected, then the soldier's
        cooldown is started.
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
