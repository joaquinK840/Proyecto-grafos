from typing import Optional

if __package__.startswith("backend."):
    from .engineer_status import EngineerStatus
    from ...utils.number_validator import validate_identifier
else:
    from core.ingeniero.engineer_status import EngineerStatus
    from utils.number_validator import validate_identifier


class Engineer:
    """A member of the crews that rebuild destroyed bridges.

    Team decision for "la reconstrucción ... ocupará a N personas" (point 3):
    the N people are engineers the player buys. They appear at the base,
    only walk, never attack and never enter a tower. Their trips are
    decided by the repair queue, not by the player.

    State:
        status: AT_BASE, IN_TRANSIT or REPAIRING.
        location_id: GE vertex where it stands (None while walking).
    """

    def __init__(self, engineer_id: str, base_id: str):
        """Create an engineer at the base.

        Receives:
            engineer_id: unique, immutable identifier (``engineer-01``).
            base_id: GE base, where every bought engineer appears.
        Returns:
            None.
        Raises:
            TypeError / ValueError: if an identifier is invalid.
        """
        self._id = validate_identifier(engineer_id, "engineer_id")
        self._status = EngineerStatus.AT_BASE
        self._location_id: Optional[str] = validate_identifier(base_id, "base_id")

    def get_id(self) -> str:
        """Return the engineer identifier.

        Receives: nothing.
        Returns:
            str: identifier.
        """
        return self._id

    def get_status(self) -> EngineerStatus:
        """Return where the engineer is.

        Receives: nothing.
        Returns:
            EngineerStatus: current state.
        """
        return self._status

    def get_location_id(self) -> Optional[str]:
        """Return the GE vertex where it stands.

        Receives: nothing.
        Returns:
            Optional[str]: base or repair site; None while walking.
        """
        return self._location_id

    def is_available(self) -> bool:
        """Tell whether it can join a new repair crew.

        Receives: nothing.
        Returns:
            bool: True only when it is waiting at the base.
        """
        return self._status is EngineerStatus.AT_BASE

    def depart(self) -> None:
        """Start walking (to a bridge or back to the base).

        Receives: nothing.
        Returns:
            None.
        Raises:
            ValueError: if it is already walking.
        """
        if self._status is EngineerStatus.IN_TRANSIT:
            raise ValueError(f"engineer {self._id} is already walking")
        self._status = EngineerStatus.IN_TRANSIT
        self._location_id = None

    def start_repair(self, site_id: str) -> None:
        """Start working at an end of a bridge.

        Receives:
            site_id: vertex (end of the bridge) where it works.
        Returns:
            None.
        Raises:
            ValueError: if it is already repairing.
        """
        if self._status is EngineerStatus.REPAIRING:
            raise ValueError(f"engineer {self._id} is already repairing")
        self._status = EngineerStatus.REPAIRING
        self._location_id = validate_identifier(site_id, "site_id")

    def back_at_base(self, base_id: str) -> None:
        """Become available again at the base.

        Receives:
            base_id: GE base.
        Returns:
            None.
        """
        self._status = EngineerStatus.AT_BASE
        self._location_id = validate_identifier(base_id, "base_id")
