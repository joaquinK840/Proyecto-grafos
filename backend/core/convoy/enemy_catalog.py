from types import MappingProxyType

if __package__.startswith("backend."):
    from .enemy_stats import EnemyStats
    from .enemy_type import EnemyType
    from ...utils.number_validator import validate_enum
else:
    from core.convoy.enemy_stats import EnemyStats
    from core.convoy.enemy_type import EnemyType
    from utils.number_validator import validate_enum


# Fixed values of the table in point 6 of the project statement (read-only).
ENEMY_CATALOG = MappingProxyType({
    EnemyType.TANK: EnemyStats(max_resistance=200, reward=150),
    EnemyType.TRUCK: EnemyStats(max_resistance=100, reward=100),
    EnemyType.ROBOT: EnemyStats(max_resistance=50, reward=50),
})


def get_enemy_stats(enemy_type: EnemyType) -> EnemyStats:
    """Return the characteristics of a machine type.

    Receives:
        enemy_type: EnemyType to look up.
    Returns:
        EnemyStats: immutable stats of that type.
    Raises:
        TypeError: if the value is not an EnemyType.
    """
    return ENEMY_CATALOG[validate_enum(enemy_type, EnemyType, "enemy_type")]
