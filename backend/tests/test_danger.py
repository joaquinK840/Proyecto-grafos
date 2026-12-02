import unittest

from backend.core.navegacion.funciones.build_danger_weights import build_danger_weights
from backend.core.navegacion.funciones.corridor_danger import corridor_danger
from backend.core.navegacion.funciones.danger_rate import danger_rate
from backend.core.tropa.soldier_type import SoldierType
from backend.tests.combat_fixtures import make_tower, station
from backend.tests.maze_fixtures import diamond_maze

INFANTRY, SNIPER, ARTILLERY = SoldierType.INFANTRY, SoldierType.SNIPER, SoldierType.ARTILLERY


class DangerRateTests(unittest.TestCase):
    """D(q) = Σ d_s · f_s for the soldiers that reach q."""

    def test_sums_damage_per_second_of_soldiers_in_range(self):
        tower = make_tower(x=10, y=10)
        station(tower, "inf", INFANTRY)   # 10 * 1   = 10, range 5
        station(tower, "snp", SNIPER)     # 50 * 0.5 = 25, range 20
        self.assertEqual(danger_rate((12, 10), [tower], beta=0), 35)
        self.assertEqual(danger_rate((25, 10), [tower], beta=0), 25)  # only the sniper
        self.assertEqual(danger_rate((60, 10), [tower], beta=0), 0)

    def test_artillery_counts_once(self):
        tower = make_tower()
        station(tower, "art", ARTILLERY)  # 100 * 0.2 = 20, no matter how many machines
        self.assertEqual(danger_rate((12, 10), [tower], beta=0), 20)

    def test_height_extends_the_danger_zone(self):
        tower = make_tower(height=2)
        station(tower, "inf", INFANTRY)
        self.assertEqual(danger_rate((18, 10), [tower], beta=0), 0)
        self.assertEqual(danger_rate((18, 10), [tower], beta=0.5), 10)  # R_ef = 10

    def test_soldiers_in_transit_do_not_count(self):
        tower = make_tower()
        station(tower, "inf", INFANTRY)
        tower.leave("inf")
        self.assertEqual(danger_rate((10, 10), [tower], beta=0), 0)


class CorridorDangerTests(unittest.TestCase):
    """P(e) and w(e) = t(e) + α · P(e) on the diamond maze."""

    def setUp(self):
        self.maze = diamond_maze()
        self.edges = {edge.get_id(): edge for edge in self.maze.get_edges()}
        # Artillery (rate 20, range 15) above UP: reaches UP and the
        # midpoints of c1 and c2, but neither IN nor OUT.
        self.tower = make_tower(x=30, y=33)
        station(self.tower, "art", ARTILLERY)

    def test_average_of_three_points_times_travel_time(self):
        # c1: D(IN)=0, D(mid)=20, D(UP)=20 -> mean 40/3, t = 10
        self.assertAlmostEqual(corridor_danger(self.edges["c1"], [self.tower], 0), 400 / 3)
        self.assertEqual(corridor_danger(self.edges["c3"], [self.tower], 0), 0)

    def test_weights_with_alpha(self):
        weights = build_danger_weights(self.maze.get_edges(), [self.tower], alpha=1.5, beta=0)
        self.assertAlmostEqual(weights["c1"], 10 + 1.5 * 400 / 3)
        self.assertEqual(weights["c3"], 12)

    def test_alpha_zero_is_travel_time(self):
        weights = build_danger_weights(self.maze.get_edges(), [self.tower], alpha=0, beta=0)
        self.assertEqual(weights, {"c1": 10, "c2": 10, "c3": 12, "c4": 12})
        with self.assertRaises(ValueError):
            build_danger_weights(self.maze.get_edges(), [self.tower], alpha=-1, beta=0)


if __name__ == "__main__":
    unittest.main()
