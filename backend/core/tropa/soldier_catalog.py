from types import MappingProxyType

if __package__.startswith("backend."):
    from .soldier_stats import SoldierStats
    from .soldier_type import SoldierType
    from .targeting_mode import TargetingMode
    from ...utils.number_validator import validate_enum
else:
    from core.tropa.soldier_stats import SoldierStats
    from core.tropa.soldier_type import SoldierType
    from core.tropa.targeting_mode import TargetingMode
    from utils.number_validator import validate_enum


# Combat values from point 5. Purchase prices are scenario configuration;
# the mapping is read-only so combat characteristics cannot change at runtime.
SOLDIER_CATALOG = MappingProxyType({
    SoldierType.INFANTRY: SoldierStats(
        damage=10, base_range=5, attack_frequency=1, targeting=TargetingMode.WEAKEST,
    ),
    SoldierType.SNIPER: SoldierStats(
        damage=50, base_range=20, attack_frequency=0.5, targeting=TargetingMode.WEAKEST,
    ),
    SoldierType.ARTILLERY: SoldierStats(
        damage=100, base_range=15, attack_frequency=0.2, targeting=TargetingMode.ALL,
    ),
})


def get_soldier_stats(soldier_type: SoldierType) -> SoldierStats:
    """Return the characteristics of a soldier specialty.

    Receives:
        soldier_type: SoldierType to look up.
    Returns:
        SoldierStats: the immutable stats of that specialty.
    Raises:
        TypeError: if the value is not a SoldierType.
    """
    return SOLDIER_CATALOG[validate_enum(soldier_type, SoldierType, "soldier_type")]
