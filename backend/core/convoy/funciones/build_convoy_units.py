if __package__.startswith("backend."):
    from ..enemy_type import EnemyType
    from ..enemy_unit import EnemyUnit
else:
    from core.convoy.enemy_type import EnemyType
    from core.convoy.enemy_unit import EnemyUnit


def build_convoy_units(counts: dict) -> list:
    """Create the machines of the convoy from the amounts in the scenario.

    Receives:
        counts: {EnemyType or its value ("tank", "truck", "robot"): amount},
            for example ``scenario.get_convoy()``.
    Returns:
        list[EnemyUnit]: every machine with full resistance, ordered by id.
    How it works:
        Ids are ``<type>-<number>`` with zero padding (``tank-01``). The
        width is max(2, digits of the largest amount) so the lexicographic
        order of the ids is the "order of identification" used to break
        ties (without padding ``tank-10`` would come before ``tank-2``).
    Raises:
        ValueError: if an amount is negative or not an integer, or the
            convoy would be empty.
    """
    amounts = {}
    for key, amount in counts.items():
        enemy_type = key if isinstance(key, EnemyType) else EnemyType(key)
        if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
            raise ValueError(f"amount of {enemy_type.value} must be a non-negative integer")
        amounts[enemy_type] = amount

    total = sum(amounts.values())
    if total == 0:
        raise ValueError("the convoy must have at least one machine")

    width = max(2, len(str(max(amounts.values()))))
    units = [
        EnemyUnit(f"{enemy_type.value}-{number:0{width}d}", enemy_type)
        for enemy_type, amount in amounts.items()
        for number in range(1, amount + 1)
    ]
    return sorted(units, key=lambda unit: unit.get_id())
