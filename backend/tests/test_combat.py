import unittest

from backend.core.combate.funciones.effective_range import effective_range
from backend.core.combate.funciones.resolve_combat_tick import resolve_combat_tick
from backend.core.tropa.soldier_type import SoldierType
from backend.tests.combat_fixtures import ROBOT, TANK, TRUCK, machines, make_tower, station

INFANTRY, SNIPER, ARTILLERY = SoldierType.INFANTRY, SoldierType.SNIPER, SoldierType.ARTILLERY
NEAR = (12, 10)  # 2 units from a tower at (10, 10)


class EffectiveRangeTests(unittest.TestCase):
    """R_ef = R_base · (1 + β · z)."""

    def test_formula(self):
        self.assertAlmostEqual(effective_range(5, 2, 0.5), 10)
        self.assertEqual(effective_range(20, 3, 0), 20)

    def test_invalid_values(self):
        with self.assertRaises(ValueError):
            effective_range(5, 1, -0.1)
        with self.assertRaises(ValueError):
            effective_range(5, -1, 0.1)


class TargetSelectionTests(unittest.TestCase):
    """Who each specialty attacks."""

    def test_infantry_hits_the_weakest_with_ties_by_id(self):
        tower = make_tower()
        station(tower, "s1", INFANTRY)
        enemies = machines(("robot-02", ROBOT), ("tank-01", TANK), ("robot-01", ROBOT))

        report = resolve_combat_tick([tower], enemies, NEAR, now=1, beta=0)

        self.assertEqual(report.get_events()[0].target_ids, ("robot-01",))

    def test_weakest_is_by_current_resistance(self):
        tower = make_tower()
        station(tower, "s1", INFANTRY)
        enemies = machines(("robot-01", ROBOT), ("robot-02", ROBOT))
        enemies[1].receive_damage(5)  # robot-02 now 45 HP

        report = resolve_combat_tick([tower], enemies, NEAR, now=1, beta=0)

        self.assertEqual(report.get_events()[0].target_ids, ("robot-02",))

    def test_artillery_hits_every_living_machine(self):
        tower = make_tower()
        station(tower, "s1", ARTILLERY)
        enemies = machines(("robot-01", ROBOT), ("truck-01", TRUCK), ("tank-01", TANK))

        report = resolve_combat_tick([tower], enemies, NEAR, now=1, beta=0)

        event = report.get_events()[0]
        self.assertEqual(event.target_ids, ("robot-01", "tank-01", "truck-01"))
        self.assertEqual(event.killed_ids, ("robot-01", "truck-01"))
        self.assertEqual(report.get_total_reward(), 50 + 100)
        self.assertEqual(enemies[2].get_resistance(), 100)


class RangeAndTimingTests(unittest.TestCase):
    """Range, height bonus, arrival instant and cooldown."""

    def test_out_of_range_does_not_attack_and_keeps_the_cooldown(self):
        tower = make_tower()
        soldier = station(tower, "s1", INFANTRY)
        enemies = machines(("robot-01", ROBOT))

        far = resolve_combat_tick([tower], enemies, (40, 10), now=1, beta=0)

        self.assertEqual(far.get_events(), [])
        self.assertTrue(soldier.can_attack(1))

    def test_height_extends_the_range(self):
        far_point = (18, 10)  # 8 units away; infantry base range is 5
        low = make_tower("L", height=0)
        high = make_tower("H", height=2)  # R_ef = 5 * (1 + 0.5 * 2) = 10
        station(low, "low", INFANTRY)
        station(high, "high", INFANTRY)
        enemies = machines(("tank-01", TANK))

        report = resolve_combat_tick([low, high], enemies, far_point, now=1, beta=0.5)

        self.assertEqual([e.tower_id for e in report.get_events()], ["H"])

    def test_no_attack_in_the_arrival_instant(self):
        tower = make_tower()
        station(tower, "s1", INFANTRY, time=5)
        enemies = machines(("tank-01", TANK))

        self.assertEqual(resolve_combat_tick([tower], enemies, NEAR, now=5, beta=0).get_events(), [])
        self.assertEqual(len(resolve_combat_tick([tower], enemies, NEAR, now=5.5, beta=0).get_events()), 1)

    def test_attack_cadence(self):
        tower = make_tower()
        station(tower, "s1", INFANTRY)  # 1 attack per second
        enemies = machines(("tank-01", TANK))
        attacks = [
            len(resolve_combat_tick([tower], enemies, NEAR, now=t / 2, beta=0).get_events())
            for t in range(1, 7)  # 0.5, 1.0, ..., 3.0
        ]
        self.assertEqual(attacks, [1, 0, 1, 0, 1, 0])


class SequentialResolutionTests(unittest.TestCase):
    """Attacks are applied one after another in a fixed order."""

    def test_next_soldier_retargets_after_a_kill(self):
        tower = make_tower()
        station(tower, "s1", SNIPER)
        station(tower, "s2", SNIPER)
        enemies = machines(("robot-01", ROBOT), ("robot-02", ROBOT))

        report = resolve_combat_tick([tower], enemies, NEAR, now=1, beta=0)

        self.assertEqual([e.target_ids for e in report.get_events()], [("robot-01",), ("robot-02",)])
        self.assertEqual(report.get_killed_ids(), ["robot-01", "robot-02"])
        self.assertEqual(report.get_total_reward(), 100)

    def test_destroyed_machine_is_not_attacked_and_pays_once(self):
        tower = make_tower()
        station(tower, "s1", ARTILLERY)
        enemies = machines(("robot-01", ROBOT), ("tank-01", TANK))

        first = resolve_combat_tick([tower], enemies, NEAR, now=1, beta=0)
        second = resolve_combat_tick([tower], enemies, NEAR, now=6, beta=0)  # period 5 s

        self.assertEqual(first.get_total_reward(), 50)
        self.assertEqual(second.get_events()[0].target_ids, ("tank-01",))
        self.assertEqual(second.get_total_reward(), 150)

    def test_update_stops_when_everyone_is_destroyed(self):
        tower = make_tower()
        station(tower, "a", ARTILLERY)
        station(tower, "b", INFANTRY)
        enemies = machines(("robot-01", ROBOT))

        report = resolve_combat_tick([tower], enemies, NEAR, now=1, beta=0)

        self.assertEqual([e.soldier_id for e in report.get_events()], ["a"])

    def test_order_is_towers_then_soldiers_by_id(self):
        tower_b = make_tower("TB", x=10, y=10)
        tower_a = make_tower("TA", x=11, y=10)
        station(tower_b, "z", INFANTRY)
        station(tower_a, "y", INFANTRY)
        station(tower_a, "x", INFANTRY)
        enemies = machines(("tank-01", TANK))

        report = resolve_combat_tick([tower_b, tower_a], enemies, NEAR, now=1, beta=0)

        self.assertEqual([(e.tower_id, e.soldier_id) for e in report.get_events()],
                         [("TA", "x"), ("TA", "y"), ("TB", "z")])


if __name__ == "__main__":
    unittest.main()
