if __package__.startswith("backend."):
    from ...convoy.enemy_type import EnemyType
    from ....utils.number_validator import validate_positive_int
    from ..wave_rules import WaveRules
else:
    from core.convoy.enemy_type import EnemyType
    from utils.number_validator import validate_positive_int
    from core.oleada.wave_rules import WaveRules


def wave_composition(rules: WaveRules, wave: int) -> dict:
    """Return how many machines of each type a wave brings.

    Receives:
        rules: WaveRules of the scenario.
        wave: wave number (1 for the first one).
    Returns:
        dict[EnemyType, int]: robots, trucks and tanks of that wave; for
        example with the defaults wave 3 -> 15 robots, 2 trucks, 2 tanks.
    How it works:
        Applies the three formulas of ``WaveRules`` with integer division,
        so trucks and tanks grow by steps. O(1).
    Raises:
        TypeError / ValueError: if the wave number is not a positive integer.
    """
    wave = validate_positive_int(wave, "wave")
    return {
        EnemyType.ROBOT: rules.initial_robots + rules.robots_per_wave * (wave - 1),
        EnemyType.TRUCK: rules.trucks_per_step * (wave // rules.truck_every),
        EnemyType.TANK: rules.tanks_per_step * (wave // rules.tank_every),
    }