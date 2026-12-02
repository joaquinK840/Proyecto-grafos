from types import MappingProxyType

if __package__.startswith("backend."):
    from .soldier_stats import SoldierStats
    from .soldier_type import SoldierType
    from .targeting_mode import TargetingMode
else:
    from core.tropa.soldier_stats import SoldierStats
    from core.tropa.soldier_type import SoldierType
    from core.tropa.targeting_mode import TargetingMode


# Fixed values of the table in point 5 of the project statement. The
# mapping is read-only (MappingProxyType) so no code can change it at runtime.
SOLDIER_CATALOG = MappingProxyType({
    SoldierType.INFANTRY: SoldierStats(
        cost=100, damage=10, base_range=5, attack_frequency=1, targeting=TargetingMode.WEAKEST,
    ),
    SoldierType.SNIPER: SoldierStats(
        cost=300, damage=50, base_range=20, attack_frequency=0.5, targeting=TargetingMode.WEAKEST,
    ),
    SoldierType.ARTILLERY: SoldierStats(
        cost=500, damage=100, base_range=15, attack_frequency=0.2, targeting=TargetingMode.ALL,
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
    if not isinstance(soldier_type, SoldierType):
        raise TypeError("soldier_type must be a SoldierType")
    return SOLDIER_CATALOG[soldier_type]
