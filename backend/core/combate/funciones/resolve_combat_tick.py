if __package__.startswith("backend."):
    from ..combat_report import CombatReport
    from .apply_attack import apply_attack
    from .select_targets import select_targets
    from .soldier_reaches import soldier_reaches
else:
    from core.combate.combat_report import CombatReport
    from core.combate.funciones.apply_attack import apply_attack
    from core.combate.funciones.select_targets import select_targets
    from core.combate.funciones.soldier_reaches import soldier_reaches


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
                return CombatReport(events)
            if not soldier.can_attack(now):
                continue
            if not soldier_reaches(tower, soldier, target_position, beta):
                continue
            targets = select_targets(soldier.get_stats().targeting, alive)
            events.append(apply_attack(tower, soldier, targets, now))
    return CombatReport(events)

