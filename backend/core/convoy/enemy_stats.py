from dataclasses import dataclass


@dataclass(frozen=True)
class EnemyStats:
    """Immutable characteristics of a machine type (table of point 6).

    Attributes:
        max_resistance: HP the machine starts with.
        reward: budget earned once when the machine is destroyed.
    """

    max_resistance: int
    reward: int
