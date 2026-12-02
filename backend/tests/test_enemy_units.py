import unittest

from backend.core.convoy.enemy_catalog import ENEMY_CATALOG, get_enemy_stats
from backend.core.convoy.enemy_type import EnemyType
from backend.core.convoy.enemy_unit import EnemyUnit


class EnemyCatalogTests(unittest.TestCase):
    """The catalog must match the table of point 6."""

    def test_values_match_the_statement(self):
        expected = {EnemyType.TANK: (200, 150), EnemyType.TRUCK: (100, 100), EnemyType.ROBOT: (50, 50)}
        for enemy_type, (resistance, reward) in expected.items():
            stats = get_enemy_stats(enemy_type)
            self.assertEqual((stats.max_resistance, stats.reward), (resistance, reward))

    def test_catalog_is_read_only(self):
        with self.assertRaises(TypeError):
            ENEMY_CATALOG[EnemyType.TANK] = None


class EnemyUnitTests(unittest.TestCase):
    """Damage, destruction and the single reward."""

    def test_damage_accumulates_and_reward_is_given_once(self):
        truck = EnemyUnit("truck-01", EnemyType.TRUCK)
        self.assertEqual(truck.receive_damage(60), 0)
        self.assertEqual(truck.get_resistance(), 40)
        self.assertEqual(truck.receive_damage(100), 100)  # overkill: resistance stops at 0
        self.assertEqual(truck.get_resistance(), 0)
        self.assertFalse(truck.is_alive())
        with self.assertRaises(ValueError):
            truck.receive_damage(10)  # destroyed machines receive no attacks

    def test_invalid_damage(self):
        with self.assertRaises(ValueError):
            EnemyUnit("robot-01", EnemyType.ROBOT).receive_damage(0)


if __name__ == "__main__":
    unittest.main()
