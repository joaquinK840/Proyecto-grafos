import unittest

from backend.core.convoy.convoy import Convoy
from backend.core.convoy.convoy_status import ConvoyStatus
from backend.core.convoy.enemy_type import EnemyType
from backend.core.convoy.funciones.build_convoy_units import build_convoy_units
from backend.tests.maze_fixtures import diamond_maze


def ids(items) -> list:
    """Return the identifiers of units or vertices."""
    return [item.get_id() for item in items]


class BuildConvoyUnitsTests(unittest.TestCase):
    """Machines generated from the JSON amounts."""

    def test_zero_padded_ids_in_identification_order(self):
        units = build_convoy_units({"tank": 2, "truck": 1, "robot": 10})
        self.assertEqual(
            ids(units),
            [f"robot-{n:02d}" for n in range(1, 11)] + ["tank-01", "tank-02", "truck-01"],
        )
        self.assertEqual(units[-1].get_type(), EnemyType.TRUCK)

    def test_width_grows_with_the_largest_amount(self):
        units = build_convoy_units({EnemyType.ROBOT: 120})
        self.assertEqual((units[0].get_id(), units[-1].get_id()), ("robot-001", "robot-120"))

    def test_invalid_amounts(self):
        with self.assertRaises(ValueError):
            build_convoy_units({"tank": -1})
        with self.assertRaises(ValueError):
            build_convoy_units({"tank": 0, "truck": 0, "robot": 0})
        with self.assertRaises(ValueError):
            build_convoy_units({"plane": 1})


class ConvoyMovementTests(unittest.TestCase):
    """One shared position; corridor by corridor; no turning back inside."""

    def setUp(self):
        self.maze = diamond_maze()
        self.convoy = Convoy(build_convoy_units({"tank": 1, "robot": 2}), self.maze.get_entry())
        self.c1 = next(edge for edge in self.maze.get_edges() if edge.get_id() == "c1")

    def test_position_is_interpolated_inside_the_corridor(self):
        self.assertEqual(self.convoy.position(0), (10, 20))
        self.convoy.start_corridor(self.c1, 0)  # IN (10, 20) -> UP (30, 30), 10 s
        self.assertEqual(self.convoy.position(5), (20, 25))
        self.assertEqual(self.convoy.position(10), (30, 30))
        self.assertEqual(self.convoy.position(99), (30, 30))  # clamped

    def test_cannot_change_direction_inside_a_corridor(self):
        self.convoy.start_corridor(self.c1, 0)
        c3 = next(edge for edge in self.maze.get_edges() if edge.get_id() == "c3")
        with self.assertRaises(ValueError):
            self.convoy.start_corridor(c3, 1)

    def test_corridor_must_leave_the_current_vertex(self):
        c4 = next(edge for edge in self.maze.get_edges() if edge.get_id() == "c4")
        with self.assertRaises(ValueError):
            self.convoy.start_corridor(c4, 0)

    def test_update_reaches_the_next_intersection(self):
        self.convoy.start_corridor(self.c1, 0)
        self.assertFalse(self.convoy.update(9.5))
        self.assertTrue(self.convoy.update(10))
        self.assertEqual(self.convoy.get_status(), ConvoyStatus.AT_VERTEX)
        self.assertEqual(self.convoy.get_current_vertex().get_id(), "UP")
        self.assertEqual(self.convoy.get_previous_vertex().get_id(), "IN")
        self.assertEqual(ids(self.convoy.get_visited()), ["IN", "UP"])

    def test_formation_shares_position_while_machines_die(self):
        self.convoy.start_corridor(self.c1, 0)
        robot = self.convoy.get_alive_units()[0]
        robot.receive_damage(50)
        self.assertEqual(len(self.convoy.get_alive_units()), 2)
        self.assertEqual(self.convoy.position(5), (20, 25))
        self.assertFalse(self.convoy.is_destroyed())
        for unit in self.convoy.get_alive_units():
            unit.receive_damage(500)
        self.assertTrue(self.convoy.is_destroyed())


if __name__ == "__main__":
    unittest.main()
