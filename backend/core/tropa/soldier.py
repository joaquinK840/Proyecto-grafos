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

    State (one location at a time, point 11):
        status: AT_BASE, AT_POSITION, IN_TRANSIT or IN_TOWER.
        location_id: GE vertex where it stands (base, position or tower);
            None while it is in transit (the transport knows where it is).
        tower_id: tower where it is stationed (None otherwise).
        arrived_at: time it arrived at its tower.
        next_attack_at: earliest time of its next attack (None until it
            attacks for the first time).
    """

    def __init__(self, soldier_id: str, soldier_type: SoldierType, base_id: str):
        """Create a soldier at the base.

        Receives:
            soldier_id: unique, immutable identifier.
            soldier_type: SoldierType of the soldier.
            base_id: id of the GE base, where every bought soldier appears.
        Returns:
            None.
        How it works:
            Validates the identifiers, looks up the stats of its specialty
            and starts it AT_BASE located at the base (point 7).
        Raises:
            TypeError / ValueError: if the identifiers or type are invalid.
        """
        self._id = validate_identifier(soldier_id, "soldier_id")
        self._stats = get_soldier_stats(soldier_type)
        self._type = soldier_type
        self._status = SoldierStatus.AT_BASE
        self._location_id: Optional[str] = validate_identifier(base_id, "base_id")
        self._tower_id: Optional[str] = None
        self._arrived_at: Optional[float] = None
        self._next_attack_at: Optional[float] = None
        self._reserved_for_flight = False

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

    def get_location_id(self) -> Optional[str]:
        """Return the GE vertex where the soldier stands.

        Receives: nothing.
        Returns:
            Optional[str]: base, position or tower id; None in transit.
        """
        return self._location_id

    def is_available(self) -> bool:
        """Tell whether the soldier can be given a new order.

        Receives: nothing.
        Returns:
            bool: True unless it is travelling or already booked by a
            helicopter that is coming to collect it (points 7 and 9: the
            availability of the soldiers is checked before accepting).
        """
        return self._status is not SoldierStatus.IN_TRANSIT and not self._reserved_for_flight

    def reserve_for_flight(self) -> None:
        """Book the soldier for a helicopter that is coming to collect it.

        Receives: nothing.
        Returns:
            None.
        How it works:
            While booked, it stays where it is (in a tower it keeps
            attacking) but no other order can take it.
        Raises:
            ValueError: if it is not available.
        """
        if not self.is_available():
            raise ValueError(f"soldier {self._id} is not available")
        self._reserved_for_flight = True

    def release_flight_reservation(self) -> None:
        """Remove the helicopter booking (pickup reached or flight cancelled).

        Receives: nothing.
        Returns:
            None.
        """
        self._reserved_for_flight = False

    def cooldown_left(self, now: float) -> float:
        """Return how many seconds it still waits before its next attack.

        Receives:
            now: current logical time.
        Returns:
            float: 0 when it may fire (or never fired), otherwise the
            seconds until ``next_attack_at``.
        """
        if self._next_attack_at is None:
            return 0.0
        return max(0.0, self._next_attack_at - now)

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
        self._location_id = tower_id
        self._tower_id = tower_id
        self._arrived_at = arrival
        self._next_attack_at = None

    def leave_tower(self) -> None:
        """Take the soldier out of its tower (it starts moving).

        Receives: nothing.
        Returns:
            None.
        How it works:
            Sets IN_TRANSIT and clears the location, the tower data and the
            cooldown. Called by ``Tower.leave`` so tower and soldier agree.
        Raises:
            ValueError: if it is not in a tower.
        """
        if self._status is not SoldierStatus.IN_TOWER:
            raise ValueError(f"soldier {self._id} is not in a tower")
        self._status = SoldierStatus.IN_TRANSIT
        self._location_id = None
        self._tower_id = None
        self._arrived_at = None
        self._next_attack_at = None

    def depart(self) -> None:
        """Start a transport from the base or from a position.

        Receives: nothing.
        Returns:
            None.
        How it works:
            Sets IN_TRANSIT and clears the location. A soldier inside a tower
            must leave through ``Tower.leave`` instead, so the tower frees
            its place at the same time.
        Raises:
            ValueError: if it is in a tower or already in transit.
        """
        if self._status not in (SoldierStatus.AT_BASE, SoldierStatus.AT_POSITION):
            raise ValueError(f"soldier {self._id} cannot depart from state {self._status.value}")
        self._status = SoldierStatus.IN_TRANSIT
        self._location_id = None

    def stand_at(self, vertex_id: str, is_base: bool) -> None:
        """Finish a transport at a GE vertex that is not a built tower.

        Receives:
            vertex_id: vertex where it stops.
            is_base: True if that vertex is the base.
        Returns:
            None.
        How it works:
            Sets AT_BASE or AT_POSITION and remembers the vertex, so it can
            receive a new order from there later.
        Raises:
            ValueError: if it was not in transit.
        """
        if self._status is not SoldierStatus.IN_TRANSIT:
            raise ValueError(f"soldier {self._id} is not in transit")
        self._status = SoldierStatus.AT_BASE if is_base else SoldierStatus.AT_POSITION
        self._location_id = validate_identifier(vertex_id, "vertex_id")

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
