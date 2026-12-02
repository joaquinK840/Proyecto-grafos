from typing import Optional

if __package__.startswith("backend."):
    from .soldier_catalog import get_soldier_stats
    from .soldier_stats import SoldierStats
    from .soldier_status import SoldierStatus
    from .soldier_type import SoldierType
    from .funciones.can_attack import can_attack
    from ...utils.number_validator import validate_identifier, validate_non_negative
else:
    from core.tropa.soldier_catalog import get_soldier_stats
    from core.tropa.soldier_stats import SoldierStats
    from core.tropa.soldier_status import SoldierStatus
    from core.tropa.soldier_type import SoldierType
    from core.tropa.funciones.can_attack import can_attack
    from utils.number_validator import validate_identifier, validate_non_negative


class Soldier:
    """A defensive unit bought by the player.

    Each soldier is a distinct entity with its own identity and state; the
    fixed characteristics of its specialty come from ``SOLDIER_CATALOG``
    (``SoldierStats``), which is shared and never modified.

    State:
        status: AT_BASE, IN_TRANSIT or IN_TOWER.
        tower_id: tower where it is stationed (None otherwise).
        arrived_at: time it arrived at its tower.
        next_attack_at: earliest time of its next attack (None until it
            attacks for the first time).
    """

    def __init__(self, soldier_id: str, soldier_type: SoldierType):
        """Create a soldier at the base.

        Receives:
            soldier_id: unique, immutable identifier.
            soldier_type: SoldierType of the soldier.
        Returns:
            None.
        How it works:
            Validates the identifier, looks up the stats of its specialty
            and starts it AT_BASE (point 7: bought soldiers appear at the
            base).
        Raises:
            TypeError / ValueError: if the identifier or type are invalid.
        """
        self._id = validate_identifier(soldier_id, "soldier_id")
        self._stats = get_soldier_stats(soldier_type)
        self._type = soldier_type
        self._status = SoldierStatus.AT_BASE
        self._tower_id: Optional[str] = None
        self._arrived_at: Optional[float] = None
        self._next_attack_at: Optional[float] = None

    def get_id(self) -> str:
        """Return the soldier identifier.

        Receives: nothing.
        Returns:
            str: immutable identifier.
        """
        return self._id

    def get_type(self) -> SoldierType:
        """Return the soldier specialty.

        Receives: nothing.
        Returns:
            SoldierType: infantry, sniper or artillery.
        """
        return self._type

    def get_stats(self) -> SoldierStats:
        """Return the immutable characteristics of its specialty.

        Receives: nothing.
        Returns:
            SoldierStats: cost, damage, range, frequency and targeting.
        """
        return self._stats

    def get_status(self) -> SoldierStatus:
        """Return where the soldier is.

        Receives: nothing.
        Returns:
            SoldierStatus: current state.
        """
        return self._status

    def get_tower_id(self) -> Optional[str]:
        """Return the tower where it is stationed.

        Receives: nothing.
        Returns:
            Optional[str]: tower id, or None when not in a tower.
        """
        return self._tower_id

    def get_arrived_at(self) -> Optional[float]:
        """Return the time it arrived at its tower.

        Receives: nothing.
        Returns:
            Optional[float]: arrival time, or None when not in a tower.
        """
        return self._arrived_at

    def get_next_attack_at(self) -> Optional[float]:
        """Return the earliest time of its next attack.

        Receives: nothing.
        Returns:
            Optional[float]: time, or None if it has not attacked yet.
        """
        return self._next_attack_at

    def station_at(self, tower_id: str, time: float) -> None:
        """Station the soldier in a tower.

        Receives:
            tower_id: tower that receives it.
            time: arrival time on the logical clock (>= 0).
        Returns:
            None.
        How it works:
            Sets IN_TOWER, remembers the tower and the arrival time and
            clears the cooldown. Called by the tower when it admits the
            soldier, so both always agree.
        Raises:
            ValueError: if it is already in a tower or the time is invalid.
        """
        arrival = validate_non_negative(time, "time")
        if self._status is SoldierStatus.IN_TOWER:
            raise ValueError(f"soldier {self._id} is already in tower {self._tower_id}")
        self._status = SoldierStatus.IN_TOWER
        self._tower_id = tower_id
        self._arrived_at = arrival
        self._next_attack_at = None

    def leave_tower(self) -> None:
        """Take the soldier out of its tower (it starts moving).

        Receives: nothing.
        Returns:
            None.
        How it works:
            Sets IN_TRANSIT and clears the tower data and the cooldown.
        Raises:
            ValueError: if it is not in a tower.
        """
        if self._status is not SoldierStatus.IN_TOWER:
            raise ValueError(f"soldier {self._id} is not in a tower")
        self._status = SoldierStatus.IN_TRANSIT
        self._tower_id = None
        self._arrived_at = None
        self._next_attack_at = None

    def can_attack(self, now: float) -> bool:
        """Tell whether it may attack at a combat update.

        Receives:
            now: time of the combat update.
        Returns:
            bool: see ``funciones.can_attack``.
        """
        return can_attack(self, now)

    def register_attack(self, now: float) -> None:
        """Record an attack and start the cooldown.

        Receives:
            now: time of the attack.
        Returns:
            None.
        How it works:
            The next attack is allowed at ``now + 1 / attack_frequency``.
        Raises:
            ValueError: if it could not attack at that time.
        """
        if not self.can_attack(now):
            raise ValueError(f"soldier {self._id} cannot attack at {now}")
        self._next_attack_at = now + self._stats.attack_period
