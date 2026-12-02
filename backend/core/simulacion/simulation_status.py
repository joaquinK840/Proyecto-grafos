from enum import Enum


class SimulationStatus(Enum):
    """State of a confrontation.

    Values:
        SETUP: built, soldiers can be placed; the clock is stopped.
        RUNNING: the clock is advancing.
        VICTORY_ELIMINATION: every enemy machine was destroyed.
        DEFEAT: at least one living machine reached the exit.
        VICTORY_RESISTANCE: the time limit arrived without the convoy at the exit.
    """

    SETUP = "setup"
    RUNNING = "running"
    VICTORY_ELIMINATION = "victory_elimination"
    DEFEAT = "defeat"
    VICTORY_RESISTANCE = "victory_resistance"

    @property
    def is_finished(self) -> bool:
        """Tell whether this state is a final result.

        Receives: nothing.
        Returns:
            bool: True for the three end conditions of point 11.
        """
        return self not in (SimulationStatus.SETUP, SimulationStatus.RUNNING)
