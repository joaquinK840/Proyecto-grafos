from enum import Enum


class SimulationStatus(Enum):
    """State of a confrontation.

    Values:
        SETUP: built, soldiers can be placed; the clock is stopped.
        RUNNING: the clock is advancing.
        DEFEAT: at least one living machine reached the exit.
        VICTORY_RESISTANCE: the time limit arrived and no wave reached the
            exit. Destroying a wave does not end the game: the next wave
            starts at once, so resisting is the only victory.
    """

    SETUP = "setup"
    RUNNING = "running"
    DEFEAT = "defeat"
    VICTORY_RESISTANCE = "victory_resistance"

    @property
    def is_finished(self) -> bool:
        """Tell whether this state is a final result.

        Receives: nothing.
        Returns:
            bool: True for the two end conditions (defeat or resistance).
        """
        return self not in (SimulationStatus.SETUP, SimulationStatus.RUNNING)
