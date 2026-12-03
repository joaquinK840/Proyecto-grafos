import unittest

from backend.core.tropa.soldier import Soldier
from backend.core.tropa.soldier_catalog import SOLDIER_CATALOG, get_soldier_stats
from backend.core.tropa.soldier_status import SoldierStatus
from backend.core.tropa.soldier_type import SoldierType
from backend.core.tropa.targeting_mode import TargetingMode
from backend.tests.combat_fixtures import make_tower


class SoldierCatalogTests(unittest.TestCase):
    """The catalog must match the table of point 5 and never change."""

    def test_values_match_the_statement(self):
        expected = {
            SoldierType.INFANTRY: (100, 10, 5, 1, TargetingMode.WEAKEST),
            SoldierType.SNIPER: (300, 50, 20, 0.5, TargetingMode.WEAKEST),
            SoldierType.ARTILLERY: (500, 100, 15, 0.2, TargetingMode.ALL),
        }
        for soldier_type, values in expected.items():
            stats = get_soldier_stats(soldier_type)
            self.assertEqual(
                (stats.cost, stats.damage, stats.base_range, stats.attack_frequency, stats.targeting),
                values,
            )

    def test_attack_periods(self):
        periods = [get_soldier_stats(t).attack_period for t in SoldierType]
        for period, expected in zip(periods, [1, 2, 5]):
            self.assertAlmostEqual(period, expected)

    def test_catalog_is_read_only(self):
        with self.assertRaises(TypeError):
            SOLDIER_CATALOG[SoldierType.INFANTRY] = None
        with self.assertRaises(Exception):
            get_soldier_stats(SoldierType.INFANTRY).damage = 999

    def test_invalid_type(self):
        with self.assertRaises(TypeError):
            Soldier("s1", "infantry", "B")


class SoldierStateTests(unittest.TestCase):
    """Per-soldier state: each soldier is its own entity."""

    def test_soldiers_of_the_same_type_do_not_share_state(self):
        tower = make_tower()
        first, second = Soldier("s1", SoldierType.INFANTRY, "B"), Soldier("s2", SoldierType.INFANTRY, "B")
        tower.arrive(first, 0)
        self.assertEqual(first.get_status(), SoldierStatus.IN_TOWER)
        self.assertEqual(second.get_status(), SoldierStatus.AT_BASE)

    def test_soldier_at_base_or_in_transit_cannot_attack(self):
        soldier = Soldier("s1", SoldierType.SNIPER, "B")
        self.assertFalse(soldier.can_attack(100))
        tower = make_tower()
        tower.arrive(soldier, 0)
        tower.leave("s1")
        self.assertEqual(soldier.get_status(), SoldierStatus.IN_TRANSIT)
        self.assertFalse(soldier.can_attack(100))

    def test_one_location_at_a_time(self):
        soldier = Soldier("s1", SoldierType.INFANTRY, "B")
        self.assertEqual((soldier.get_location_id(), soldier.is_available()), ("B", True))
        soldier.depart()
        self.assertEqual((soldier.get_status(), soldier.get_location_id()), (SoldierStatus.IN_TRANSIT, None))
        self.assertFalse(soldier.is_available())
        with self.assertRaises(ValueError):
            soldier.depart()  # already moving
        soldier.stand_at("P1", is_base=False)
        self.assertEqual((soldier.get_status(), soldier.get_location_id()), (SoldierStatus.AT_POSITION, "P1"))
        tower = make_tower("T")
        tower.arrive(soldier, 0)
        self.assertEqual(soldier.get_location_id(), "T")
        with self.assertRaises(ValueError):
            soldier.depart()  # leaving a tower goes through Tower.leave

    def test_attacks_from_the_next_update_after_arrival(self):
        soldier = Soldier("s1", SoldierType.INFANTRY, "B")
        make_tower().arrive(soldier, 10)
        self.assertFalse(soldier.can_attack(10))
        self.assertTrue(soldier.can_attack(10.1))

    def test_cooldown_follows_the_frequency(self):
        soldier = Soldier("s1", SoldierType.SNIPER, "B")  # 0.5 attacks/s -> every 2 s
        make_tower().arrive(soldier, 0)
        soldier.register_attack(1)
        self.assertEqual(soldier.get_next_attack_at(), 3)
        self.assertFalse(soldier.can_attack(2.9))
        self.assertTrue(soldier.can_attack(3))
        with self.assertRaises(ValueError):
            soldier.register_attack(2)

    def test_cannot_be_in_two_towers(self):
        soldier = Soldier("s1", SoldierType.INFANTRY, "B")
        make_tower("A").arrive(soldier, 0)
        with self.assertRaises(ValueError):
            make_tower("B").arrive(soldier, 1)


if __name__ == "__main__":
    unittest.main()
