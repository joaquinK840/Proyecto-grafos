import unittest

from backend.core.arista.GM.edgeGM import EdgeGM
from backend.core.grafo.GM.graphGM import GraphGM
from backend.core.presupuesto.budget import Budget
from backend.core.presupuesto.budget_errors import InsufficientBudgetError
from backend.core.simulacion.event_kind import EventKind
from backend.core.simulacion.log_kind import LogKind
from backend.core.simulacion.logical_clock import LogicalClock
from backend.core.simulacion.scheduled_event import ScheduledEvent
from backend.core.simulacion.simulation import Simulation
from backend.core.simulacion.simulation_errors import SimulationStateError
from backend.core.simulacion.simulation_status import SimulationStatus
from backend.core.tropa.soldier_status import SoldierStatus
from backend.core.tropa.soldier_type import SoldierType
from backend.core.vertice.GM.maze_vertex_role import MazeVertexRole
from backend.core.vertice.GM.vertexGM import VertexGM
from backend.tests.combat_fixtures import make_tower
from backend.tests.maze_fixtures import diamond_maze
from backend.tests.support import default_rules, install, kinds_of, make_elevated, robots_only


def corridor_maze(length: float = 1, speed: float = 1) -> GraphGM:
    """Maze with a single corridor IN (10, 20) -> OUT (11, 20)."""
    graph = GraphGM()
    entry = VertexGM("IN", 10, 20, MazeVertexRole.ENTRY)
    exit_vertex = VertexGM("OUT", 11, 20, MazeVertexRole.EXIT)
    graph.add_vertex(entry)
    graph.add_vertex(exit_vertex)
    graph.add_edge(EdgeGM("c", entry, exit_vertex, length=length, speed=speed))
    return graph


def make_simulation(maze: GraphGM, towers=(), robots=1, interval=0.1, limit=300.0,
                    budget=1000) -> Simulation:
    """Simulation in SETUP with the given maze, towers, robots per wave and budget.

    The towers are added directly (free) because these tests are about the
    clock and the combat, not about building.
    """
    rules = {**default_rules(), "wave_rules": robots_only(robots)}
    simulation = Simulation(maze, make_elevated(towers), Budget(budget), alpha=0, beta=0,
                            combat_interval=interval, time_limit=limit, **rules)
    for tower in towers:
        simulation.add_tower(tower)
    return simulation


class LogicalClockTests(unittest.TestCase):
    """Agenda ordered by time, then by the priority of point 11."""

    def test_same_instant_follows_point_11_order(self):
        clock = LogicalClock()
        clock.schedule(ScheduledEvent(5, EventKind.TIME_LIMIT))
        clock.schedule(ScheduledEvent(5, EventKind.CONVOY_ARRIVAL))
        clock.schedule(ScheduledEvent(5, EventKind.TROOP_ARRIVAL, "trip-01"))
        clock.schedule(ScheduledEvent(5, EventKind.COMBAT_TICK))
        clock.schedule(ScheduledEvent(1, EventKind.TIME_LIMIT))
        order = [clock.pop_next() for _ in range(5)]
        self.assertEqual([(e.time, e.kind) for e in order], [
            (1, EventKind.TIME_LIMIT), (5, EventKind.COMBAT_TICK), (5, EventKind.TROOP_ARRIVAL),
            (5, EventKind.CONVOY_ARRIVAL), (5, EventKind.TIME_LIMIT),
        ])
        self.assertEqual(order[2].subject_id, "trip-01")  # the trip id survives scheduling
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
        self.assertEqual(kinds_of(entries), [LogKind.CONVOY_DECISION])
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

    def test_destroying_a_wave_starts_the_next_one_at_once(self):
        tower = make_tower(x=12, y=20)  # next to the entry IN (10, 20)
        simulation = make_simulation(diamond_maze(), [tower])
        install(simulation, tower.get_id(), SoldierType.ARTILLERY)  # pays 500 of 1000
        simulation.start()
        entries = simulation.advance(0.1)  # first combat update
        self.assertEqual(simulation.get_status(), SimulationStatus.RUNNING)
        self.assertEqual(simulation.get_budget().get_earned(), 50)  # reward added once
        self.assertEqual(kinds_of(entries)[-5:], [
            LogKind.ATTACK, LogKind.UNIT_DESTROYED, LogKind.WAVE_DEFEATED, LogKind.WAVE_STARTED,
            LogKind.CONVOY_DECISION,  # wave 2 decides at the entry at the same instant
        ])
        convoy = simulation.get_convoy()
        self.assertEqual((convoy.get_wave(), convoy.get_current_vertex().get_id()), (2, "IN"))
        self.assertEqual([u.get_id() for u in convoy.get_units()], ["w02-robot-01"])

    def test_the_pending_arrival_of_a_destroyed_wave_is_ignored(self):
        # Wave 1 dies inside its first corridor; its CONVOY_ARRIVAL stays in
        # the agenda and must not move wave 2.
        tower = make_tower(x=12, y=20)
        simulation = make_simulation(diamond_maze(), [tower], interval=1.0)
        install(simulation, tower.get_id(), SoldierType.ARTILLERY)
        simulation.start()
        # Wave 1 leaves IN at 0 (arrival at UP due at 10) and dies at 1;
        # wave 2 leaves at 1 (due at 11) and dies at 6 (artillery every 5 s);
        # wave 3 leaves at 6, and so on. The stale arrivals at 10 and 11 must
        # be ignored instead of moving the wave alive at that moment.
        entries = simulation.advance(12)
        self.assertEqual(simulation.get_status(), SimulationStatus.RUNNING)
        self.assertGreaterEqual(simulation.get_convoy().get_wave(), 3)
        self.assertNotIn(LogKind.CONVOY_ARRIVAL, kinds_of(entries))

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

    def test_kill_at_the_arrival_instant_is_not_a_defeat(self):
        # Wave 1 reaches the exit at t=1 and the first combat update is also
        # at t=1: the attack goes first, so the wave is defeated, not the player.
        tower = make_tower(x=11, y=21)
        simulation = make_simulation(corridor_maze(), [tower], interval=1.0)
        install(simulation, tower.get_id(), SoldierType.ARTILLERY)
        simulation.start()
        entries = simulation.advance(1.0)
        self.assertEqual(simulation.get_status(), SimulationStatus.RUNNING)
        self.assertIn(LogKind.WAVE_DEFEATED, kinds_of(entries))
        self.assertEqual(simulation.get_convoy().get_wave(), 2)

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


class RecruitmentTests(unittest.TestCase):
    """Buying soldiers with the budget (points 7 and 10)."""

    def setUp(self):
        self.tower = make_tower("T1", x=12, y=20)
        self.simulation = make_simulation(diamond_maze(), [self.tower], budget=500, limit=5)

    def test_bought_soldiers_appear_at_the_base_and_pay_their_cost(self):
        first = self.simulation.recruit_soldier(SoldierType.INFANTRY)
        second = self.simulation.recruit_soldier(SoldierType.SNIPER)
        self.assertEqual((first.get_id(), second.get_id()), ("infantry-01", "sniper-01"))
        self.assertEqual((first.get_status(), first.get_location_id()), (SoldierStatus.AT_BASE, "B"))
        self.assertEqual(self.simulation.get_budget().get_available(), 100)
        recruited = [e for e in self.simulation.get_log() if e.kind is LogKind.SOLDIER_RECRUITED]
        self.assertEqual([e.data["available"] for e in recruited], [400, 100])

    def test_insufficient_budget_changes_nothing(self):
        self.simulation.recruit_soldier(SoldierType.SNIPER)  # 200 left
        with self.assertRaises(InsufficientBudgetError):
            self.simulation.recruit_soldier(SoldierType.SNIPER)
        self.assertEqual(self.simulation.get_budget().get_available(), 200)
        self.assertEqual(len(self.simulation.get_soldiers()), 1)
        # The rejected purchase did not use an id.
        self.assertEqual(self.simulation.recruit_soldier(SoldierType.INFANTRY).get_id(), "infantry-01")

    def test_buying_is_allowed_while_running_but_not_after_the_end(self):
        with self.assertRaises(SimulationStateError):
            self.simulation.advance(1)
        self.simulation.start()
        self.simulation.recruit_soldier(SoldierType.INFANTRY)
        with self.assertRaises(SimulationStateError):
            self.simulation.start()
        self.simulation.advance(60)  # time limit 5 s
        with self.assertRaises(SimulationStateError):
            self.simulation.recruit_soldier(SoldierType.INFANTRY)


if __name__ == "__main__":
    unittest.main()
