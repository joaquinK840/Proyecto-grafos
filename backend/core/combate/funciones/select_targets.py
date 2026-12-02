if __package__.startswith("backend."):
    from ...tropa.targeting_mode import TargetingMode
else:
    from core.tropa.targeting_mode import TargetingMode


def _weakest(units: list) -> list:
    """Choose the living machine with the lowest current resistance.

    Receives:
        units: living machines in range (not empty).
    Returns:
        list: a single machine; ties are broken by identifier (point 5).
    """
    return [min(units, key=lambda unit: (unit.get_resistance(), unit.get_id()))]


def _all(units: list) -> list:
    """Choose every living machine in range (artillery).

    Receives:
        units: living machines in range.
    Returns:
        list: all of them, ordered by identifier so the result is stable.
    """
    return sorted(units, key=lambda unit: unit.get_id())


# Targeting mode -> selection rule. A new mode only needs a new row.
_RULES = {
    TargetingMode.WEAKEST: _weakest,
    TargetingMode.ALL: _all,
}


def select_targets(mode: TargetingMode, alive_units) -> list:
    """Choose the targets of an attack.

    Receives:
        mode: TargetingMode of the attacking soldier.
        alive_units: machines that are alive and in range. The whole convoy
            shares one position (point 6), so either all of them are in
            range or none is.
    Returns:
        list[EnemyUnit]: targets in the order they will be hit (empty if
        there is nobody to attack).
    """
    units = list(alive_units)
    return _RULES[mode](units) if units else []
