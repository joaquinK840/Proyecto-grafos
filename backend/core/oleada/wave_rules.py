from dataclasses import dataclass

if __package__.startswith("backend."):
    from ...utils.number_validator import validate_non_negative_int, validate_positive_int
else:
    from utils.number_validator import validate_non_negative_int, validate_positive_int


@dataclass(frozen=True)
class WaveRules:
    """How the enemy waves grow (rule of the team, replaces the fixed convoy).

    Wave n brings:
        robots = initial_robots + robots_per_wave · (n − 1)
        trucks = trucks_per_step · ⌊n / truck_every⌋
        tanks  = tanks_per_step · ⌊n / tank_every⌋
    With the defaults of the JSON (5, 5, 2, 2, 3, 2): wave 1 has 5 robots,
    every wave adds 5 robots, every 2 waves 2 more trucks and every 3 waves
    2 more tanks.

    Attributes:
        initial_robots: robots of wave 1 (> 0, so every wave has a machine).
        robots_per_wave: robots added by each new wave (>= 0).
        truck_every: waves between two truck increments (> 0).
        trucks_per_step: trucks added at each increment (>= 0).
        tank_every: waves between two tank increments (> 0).
        tanks_per_step: tanks added at each increment (>= 0).
    """

    initial_robots: int
    robots_per_wave: int
    truck_every: int
    trucks_per_step: int
    tank_every: int
    tanks_per_step: int

    def __post_init__(self):
        """Check every field (receives nothing, returns None).

        Raises:
            TypeError / ValueError: if a field is not an integer in its range.
        """
        validate_positive_int(self.initial_robots, "initial_robots")
        validate_non_negative_int(self.robots_per_wave, "robots_per_wave")
        validate_positive_int(self.truck_every, "truck_every")
        validate_non_negative_int(self.trucks_per_step, "trucks_per_step")
        validate_positive_int(self.tank_every, "tank_every")
        validate_non_negative_int(self.tanks_per_step, "tanks_per_step")