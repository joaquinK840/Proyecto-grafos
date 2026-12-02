if __package__.startswith("backend."):
    from .enemy_catalog import get_enemy_stats
    from .enemy_stats import EnemyStats
    from .enemy_type import EnemyType
    from ...utils.number_validator import validate_identifier, validate_positive
else:
    from core.convoy.enemy_catalog import get_enemy_stats
    from core.convoy.enemy_stats import EnemyStats
    from core.convoy.enemy_type import EnemyType
    from utils.number_validator import validate_identifier, validate_positive


class EnemyUnit:
    """One machine of the enemy convoy.

    Each machine has its own identity and current resistance (point 6);
    the fixed values of its type come from ``ENEMY_CATALOG``. The position
    and route are shared by the whole formation and belong to the convoy
    (point 6, not modeled yet).

    Identifiers should be generated with zero padding (``tank-01``) so the
    "order of identification" used for ties matches lexicographic order.
    """

    def __init__(self, unit_id: str, enemy_type: EnemyType):
        """Create a machine with full resistance.

        Receives:
            unit_id: unique identifier.
            enemy_type: EnemyType of the machine.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if the identifier or type are invalid.
        """
        self._id = validate_identifier(unit_id, "unit_id")
        self._stats = get_enemy_stats(enemy_type)
        self._type = enemy_type
        self._resistance = float(self._stats.max_resistance)

    def get_id(self) -> str:
        """Return the machine identifier.

        Receives: nothing.
        Returns:
            str: identifier.
        """
        return self._id

    def get_type(self) -> EnemyType:
        """Return the machine type.

        Receives: nothing.
        Returns:
            EnemyType: tank, truck or robot.
        """
        return self._type

    def get_stats(self) -> EnemyStats:
        """Return the immutable characteristics of its type.

        Receives: nothing.
        Returns:
            EnemyStats: max resistance and reward.
        """
        return self._stats

    def get_resistance(self) -> float:
        """Return the current resistance.

        Receives: nothing.
        Returns:
            float: remaining HP (0 when destroyed).
        """
        return self._resistance

    def is_alive(self) -> bool:
        """Tell whether the machine is still operative.

        Receives: nothing.
        Returns:
            bool: True while its resistance is above 0.
        """
        return self._resistance > 0

    def receive_damage(self, amount: float) -> int:
        """Apply damage to the machine.

        Receives:
            amount: damage of the attack (> 0).
        Returns:
            int: the reward of its type if THIS hit destroyed it, 0 otherwise.
        How it works:
            Subtracts the damage (never below 0). The reward is returned only
            by the hit that crosses from alive to destroyed; destroyed
            machines cannot receive more attacks, so the reward is granted a
            single time (points 5 and 11).
        Raises:
            ValueError: if the machine is already destroyed or the amount
            is not positive.
        """
        damage = validate_positive(amount, "amount")
        if not self.is_alive():
            raise ValueError(f"machine {self._id} is already destroyed")
        self._resistance = max(0.0, self._resistance - damage)
        return self._stats.reward if not self.is_alive() else 0
