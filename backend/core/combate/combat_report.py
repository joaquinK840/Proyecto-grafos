class CombatReport:
    """Result of one combat update: every attack that happened, in order."""

    def __init__(self, events: list):
        """Create the report.

        Receives:
            events: AttackEvent list, in the order the attacks happened.
        Returns:
            None.
        """
        self._events = tuple(events)

    def get_events(self) -> list:
        """Return the attacks of this update.

        Receives: nothing.
        Returns:
            list[AttackEvent]: in the order they happened.
        """
        return list(self._events)

    def get_total_reward(self) -> int:
        """Return the budget earned in this update.

        Receives: nothing.
        Returns:
            int: sum of the rewards of every destroyed machine.
        """
        return sum(event.reward for event in self._events)

    def get_killed_ids(self) -> list:
        """Return the machines destroyed in this update.

        Receives: nothing.
        Returns:
            list[str]: identifiers, in the order they were destroyed.
        """
        return [unit_id for event in self._events for unit_id in event.killed_ids]
