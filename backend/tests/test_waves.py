import unittest

from backend.core.convoy.enemy_type import EnemyType
from backend.core.oleada.funciones.build_wave_convoy import build_wave_convoy
from backend.core.oleada.funciones.wave_composition import wave_composition
from backend.core.oleada.wave_rules import WaveRules
from backend.core.vertice.GM.vertexGM import VertexGM
from backend.tests.support import default_rules, ids


class WaveCompositionTests(unittest.TestCase):
    """Wave n: 5n robots, 2 trucks every 2 waves and 2 tanks every 3 waves."""

    def test_default_rules_table(self):
        rules = default_rules()["wave_rules"]
        expected = {1: (5, 0, 0), 2: (10, 2, 0), 3: (15, 2, 2),
                    4: (20, 4, 2), 5: (25, 4, 2), 6: (30, 6, 4)}
        for wave, (robots, trucks, tanks) in expected.items():
            with self.subTest(wave=wave):
                composition = wave_composition(rules, wave)
                self.assertEqual(
                    (composition[EnemyType.ROBOT], composition[EnemyType.TRUCK],
                     composition[EnemyType.TANK]),
                    (robots, trucks, tanks))

    def test_invalid_rules_are_rejected(self):
        with self.assertRaises(ValueError):
            WaveRules(0, 5, 2, 2, 3, 2)    # a wave needs robots
        with self.assertRaises(ValueError):
            WaveRules(5, 5, 0, 2, 3, 2)    # "every 0 waves" makes no sense
        with self.assertRaises(ValueError):
            WaveRules(5, -1, 2, 2, 3, 2)


class WaveConvoyTests(unittest.TestCase):
    """Each wave is a new convoy at the entry with its own unit ids."""

    def test_convoy_of_a_wave(self):
        entry = VertexGM("IN", 0, 0)
        convoy = build_wave_convoy(default_rules()["wave_rules"], 3, entry)
        self.assertEqual(convoy.get_wave(), 3)
        self.assertIs(convoy.get_current_vertex(), entry)
        self.assertEqual(len(convoy.get_units()), 19)  # 15 robots, 2 trucks, 2 tanks
        self.assertTrue(all(unit_id.startswith("w03-") for unit_id in ids(convoy.get_units())))

    def test_ids_never_repeat_between_waves(self):
        rules = default_rules()["wave_rules"]
        seen = [unit_id for wave in range(1, 7)
                for unit_id in ids(build_wave_convoy(rules, wave, VertexGM("IN", 0, 0)).get_units())]
        self.assertEqual(len(seen), len(set(seen)))


if __name__ == "__main__":
    unittest.main()
