import unittest

from backend.core.arista.GM.edgeGM import EdgeGM
from backend.core.convoy.convoy import Convoy
from backend.core.convoy.funciones.build_convoy_units import build_convoy_units
from backend.core.grafo.GM.graphGM import GraphGM
from backend.core.simulacion.event_kind import EventKind
from backend.core.simulacion.log_kind import LogKind
from backend.core.simulacion.logical_clock import LogicalClock
from backend.core.simulacion.scheduled_event import ScheduledEvent
from backend.core.simulacion.simulation import Simulation
from backend.core.simulacion.simulation_errors import (
    SimulationStateError,
    SoldierNotFoundError,
    TowerNotFoundError,
)
from backend.core.simulacion.simulation_status import SimulationStatus
from backend.core.torre.tower_errors import TowerCapacityError
from backend.core.tropa.soldier_type import SoldierType
from backend.core.vertice.GM.maze_vertex_role import MazeVertexRole
from backend.core.vertice.GM.vertexGM import VertexGM
from backend.tests.combat_fixtures import make_tower
from backend.tests.maze_fixtures import diamond_maze


def corridor_maze(length: float = 1, speed: float = 1) -> GraphGM:
    """Maze with a single corridor IN (10, 20) -> OUT (11, 20)."""
    graph = GraphGM()
    entry = VertexGM("IN", 10, 20, MazeVertexRole.ENTRY)
    exit_vertex = VertexGM("OUT", 11, 20, MazeVertexRole.EXIT)
    graph.add_vertex(entry)
    graph.add_vertex(exit_vertex)
    graph.add_edge(EdgeGM("c", entry, exit_vertex, length=length, speed=speed))
    return graph


def make_simulation(maze: GraphGM, towers=(), units=None, interval=0.1, limit=300.0) -> Simulation:
    """Simulation in SETUP with the given maze, towers and machines."""
    convoy = Convoy(units or build_convoy_units({"robot": 1}), maze.get_entry())
    return Simulation(maze, list(towers), convoy, alpha=0, beta=0,
                      combat_interval=interval, time_limit=limit)


def kinds(entries) -> list:
    """Return the kinds of some log entries."""
    return [entry.kind for entry in entries]


class LogicalClockTests(unittest.TestCase):
    """Agenda ordered by time, then by the priority of point 11."""

    def test_same_instant_follows_point_11_order(self):
        clock = LogicalClock()
        clock.schedule(ScheduledEvent(5, EventKind.TIME_LIMIT))
        clock.schedule(ScheduledEvent(5, EventKind.CONVOY_ARRIVAL))
        clock.schedule(ScheduledEvent(5, EventKind.COMBAT_TICK))
        clock.schedule(ScheduledEvent(1, EventKind.TIME_LIMIT))
        order = [clock.pop_next() for _ in range(4)]
        self.assertEqual([(e.time, e.kind) for e in order], [
            (1, EventKind.TIME_LIMIT), (5, EventKind.COMBAT_TICK),
            (5, EventKind.CONVOY_ARRIVAL), (5, EventKind.TIME_LIMIT),
        ])
        self.assertEqual(clock.now, 5)

    def test_cannot_schedule_in_the_past(self):
        clock = LogicalClock()
        clock.advance_to(10)
        with self.assertRaises(ValueError):
            clock.schedule(ScheduledEvent(9, EventKind.COMBAT_TICK))


class SimulationFlowTests(unittest.TestCase):
    """Start, convoy decisions and combat updates on the clock."""

    def test_first_decision_happens_at_the_entry_at_t0(self):
        simulation = make_simulation(diamond_maze())
        simulation.start()
        entries = simulation.advance(0.05)
        self.assertEqual(kinds(entries), [LogKind.CONVOY_DECISION])
        self.assertEqual((entries[0].time, entries[0].data["corridor_id"]), (0, "c1"))
        self.assertAlmostEqual(simulation.get_time(), 0.05)

    def test_combat_updates_do_not_drift(self):
        simulation = make_simulation(corridor_maze(length=10_000), interval=0.1)
        simulation.start()
        for _ in range(1000):
            simulation.advance(0.1)
        self.assertEqual(simulation.get_time(), 100.0)
        upcoming = simulation.get_clock().peek_next()
        self.assertEqual((upcoming.kind, upcoming.time), (EventKind.COMBAT_TICK, 100.1))

    def test_victory_by_elimination(self):
        tower = make_tower(x=12, y=20)  # next to the entry IN (10, 20)
        simulation = make_simulation(diamond_maze(), [tower])
        simulation.place_soldier(tower.get_id(), SoldierType.ARTILLERY)
        simulation.start()
        entries = simulation.advance(5)
        self.assertEqual(simulation.get_status(), SimulationStatus.VICTORY_ELIMINATION)
        self.assertAlmostEqual(simulation.get_time(), 0.1)  # first combat update
        self.assertEqual(simulation.get_rewards(), 50)
        self.assertEqual(kinds(entries)[-3:], [LogKind.ATTACK, LogKind.UNIT_DESTROYED, LogKind.FINISHED])

    def test_defeat_when_reaching_the_exit(self):
        simulation = make_simulation(diamond_maze())
        simulation.start()
        entries = simulation.advance(60)
        self.assertEqual(simulation.get_status(), SimulationStatus.DEFEAT)
        self.assertEqual(simulation.get_time(), 20)  # fastest route IN-UP-OUT
        arrivals = [e.data["vertex"] for e in entries if e.kind is LogKind.CONVOY_ARRIVAL]
        self.assertEqual(arrivals, ["UP", "OUT"])

    def test_victory_by_resistance(self):
        simulation = make_simulation(diamond_maze(), limit=5)
        simulation.start()
        simulation.advance(60)
        self.assertEqual(simulation.get_status(), SimulationStatus.VICTORY_RESISTANCE)
        self.assertEqual(simulation.get_time(), 5)

    def test_no_updates_after_the_end(self):
        simulation = make_simulation(diamond_maze(), limit=5)
        simulation.start()
        simulation.advance(60)
        with self.assertRaises(SimulationStateError):
            simulation.advance(1)
        self.assertEqual(simulation.get_clock().pending(), 0)


class CoincidenceTests(unittest.TestCase):
    """Point 11: attacks, then presence at the exit, then the time limit."""

    def test_kill_at_the_arrival_instant_is_a_victory(self):
        # Arrival at the exit at t=1 and first combat update also at t=1.
        tower = make_tower(x=11, y=21)
        simulation = make_simulation(corridor_maze(), [tower], interval=1.0)
        simulation.place_soldier(tower.get_id(), SoldierType.ARTILLERY)
        simulation.start()
        simulation.advance(5)
        self.assertEqual(simulation.get_status(), SimulationStatus.VICTORY_ELIMINATION)
        self.assertEqual(simulation.get_time(), 1.0)

    def test_without_defenses_the_same_arrival_is_a_defeat(self):
        simulation = make_simulation(corridor_maze(), interval=1.0)
        simulation.start()
        simulation.advance(5)
        self.assertEqual(simulation.get_status(), SimulationStatus.DEFEAT)

    def test_exit_is_checked_before_the_time_limit(self):
        simulation = make_simulation(corridor_maze(), limit=1.0)
        simulation.start()
        simulation.advance(5)
        self.assertEqual(simulation.get_status(), SimulationStatus.DEFEAT)


class SetupTests(unittest.TestCase):
    """Provisional placement of soldiers before the start."""

    def setUp(self):
        self.tower = make_tower("T1", x=12, y=20)
        self.simulation = make_simulation(diamond_maze(), [self.tower])

    def test_ids_and_capacity(self):
        first = self.simulation.place_soldier("T1", SoldierType.INFANTRY)
        second = self.simulation.place_soldier("T1", SoldierType.INFANTRY)
        self.simulation.place_soldier("T1", SoldierType.SNIPER)
        self.assertEqual((first.get_id(), second.get_id()), ("infantry-01", "infantry-02"))
        with self.assertRaises(TowerCapacityError):
            self.simulation.place_soldier("T1", SoldierType.SNIPER)

    def test_unknown_tower_and_soldier(self):
        with self.assertRaises(TowerNotFoundError):
            self.simulation.place_soldier("ZZ", SoldierType.INFANTRY)
        with self.assertRaises(SoldierNotFoundError):
            self.simulation.remove_soldier("infantry-99")

    def test_remove_soldier(self):
        soldier = self.simulation.place_soldier("T1", SoldierType.INFANTRY)
        self.simulation.remove_soldier(soldier.get_id())
        self.assertEqual(self.tower.get_occupants(), [])

    def test_setup_only_before_starting(self):
        with self.assertRaises(SimulationStateError):
            self.simulation.advance(1)
        self.simulation.start()
        with self.assertRaises(SimulationStateError):
            self.simulation.place_soldier("T1", SoldierType.INFANTRY)
        with self.assertRaises(SimulationStateError):
            self.simulation.start()


if __name__ == "__main__":
    unittest.main()
