if __package__.startswith("backend."):
    from ..soldier_status import SoldierStatus
    from ....utils.tolerances import TIME_TOLERANCE
else:
    from core.tropa.soldier_status import SoldierStatus
    from utils.tolerances import TIME_TOLERANCE


def can_attack(soldier, now: float) -> bool:
    """Tell whether a soldier may attack at a combat update.

    Receives:
        soldier: Soldier to check.
        now: time of the combat update, in seconds of the logical clock.
    Returns:
        bool: True when the three conditions hold:
          1. it is stationed in a tower (in transit / at base never attack);
          2. ``now`` is strictly after its arrival: it may attack in the
             NEXT combat update after arriving (point 5). Attacks are
             resolved before arrivals in the same instant (point 11);
          3. its cooldown has elapsed: ``now >= next_attack_at``.
    How it works:
        Compares the times with ``TIME_TOLERANCE`` so values that are equal
        on paper are not split by floating point rounding.
    """
    if soldier.get_status() is not SoldierStatus.IN_TOWER:
        return False
    if now <= soldier.get_arrived_at() + TIME_TOLERANCE:
        return False
    next_attack_at = soldier.get_next_attack_at()
    return next_attack_at is None or now >= next_attack_at - TIME_TOLERANCE
