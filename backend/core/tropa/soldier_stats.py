from dataclasses import dataclass

if __package__.startswith("backend."):
    from .targeting_mode import TargetingMode
else:
    from core.tropa.targeting_mode import TargetingMode


@dataclass(frozen=True)
class SoldierStats:
    """Immutable characteristics of a soldier specialty (table of point 5).

    It is a value object shared by every soldier of the same type; the
    per-soldier state (position, cooldown...) lives in ``Soldier``.

    Attributes:
        cost: purchase price.
        damage: damage of each attack.
        base_range: R_base, range before the tower height bonus.
        attack_frequency: attacks per second.
        targeting: how targets are chosen (TargetingMode).
    """

    cost: int
    damage: float
    base_range: float
    attack_frequency: float
    targeting: TargetingMode

    @property
    def attack_period(self) -> float:
        """Return the seconds between two attacks.

        Receives: nothing.
        Returns:
            float: 1 / attack_frequency (1 s, 2 s and 5 s for the catalog).
        """
        return 1 / self.attack_frequency
