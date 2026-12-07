if __package__.startswith("backend."):
    from ..enemy_type import EnemyType
    from ..enemy_unit import EnemyUnit
    from ....utils.number_validator import validate_non_negative_int
else:
    from core.convoy.enemy_type import EnemyType
    from core.convoy.enemy_unit import EnemyUnit
    from utils.number_validator import validate_non_negative_int


def build_convoy_units(counts: dict, prefix: str = "") -> list:
    """Create the machines of the convoy from the amounts in the scenario.

    Receives:
        counts: {EnemyType or its value ("tank", "truck", "robot"): amount},
            for example ``wave_composition(rules, n)``.
        prefix: text put before every id (``"w02-"`` for wave 2), so the
            machines of different waves never share an id.
    Returns:
        list[EnemyUnit]: every machine with full resistance, ordered by id.
    How it works:
        Ids are ``<prefix><type>-<number>`` with zero padding (``tank-01``). The
        width is max(2, digits of the largest amount) so the lexicographic
        order of the ids is the "order of identification" used to break
        ties (without padding ``tank-10`` would come before ``tank-2``).
    Raises:
        TypeError: if an amount is not an integer.
        ValueError: if an amount is negative or the convoy would be empty.
    """
    amounts = {}
    for key, amount in counts.items():
        enemy_type = key if isinstance(key, EnemyType) else EnemyType(key)
        amounts[enemy_type] = validate_non_negative_int(amount, f"amount of {enemy_type.value}")

    total = sum(amounts.values())
    if total == 0:
        raise ValueError("the convoy must have at least one machine")

    width = max(2, len(str(max(amounts.values()))))
    units = [
        EnemyUnit(f"{prefix}{enemy_type.value}-{number:0{width}d}", enemy_type)
        for enemy_type, amount in amounts.items()
        for number in range(1, amount + 1)
    ]
    return sorted(units, key=lambda unit: unit.get_id())
