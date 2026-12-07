import unittest

from backend.core.grafo.grafoCommon.graph_errors import VertexNotFoundError
from backend.core.presupuesto.budget_errors import InsufficientBudgetError
from backend.core.simulacion.log_kind import LogKind
from backend.core.simulacion.simulation_errors import SimulationStateError
from backend.core.simulacion.simulation_status import SimulationStatus
from backend.core.torre.tower_errors import TowerPlacementError
from backend.tests.support import ids, kinds_of, read_scenario, simulation_service


def complete_simulation(**parameters):
    """New confrontation over ejemplo-completo.json without towers.

    Receives:
        parameters: overrides of the scenario parameters (budget, limit...).
    Returns:
        Simulation: in SETUP; by default budget 1500, towers cost 200, K = 4.
    """
    data = read_scenario()
    data["parameters"].update(parameters)
    return simulation_service(data).create()


class TowerBuildingTests(unittest.TestCase):
    """The player builds the towers on candidates, paying ``tower_cost``."""

    def setUp(self):
        self.simulation = complete_simulation()

    def test_building_charges_and_logs_the_tower(self):
        tower = self.simulation.build_tower("T5")
        self.assertEqual(tower.get_id(), "T5")
        self.assertIs(tower.get_vertex(), self.simulation.get_elevated().get_vertex("T5"))
        self.assertEqual(ids(self.simulation.get_towers()), ["T5"])
        self.assertEqual(self.simulation.get_budget().get_available(), 1300)
        entry = self.simulation.get_log()[-1]
        self.assertEqual(entry.kind, LogKind.TOWER_BUILT)
        self.assertEqual((entry.data["tower_id"], entry.data["cost"], entry.data["available"]),
                         ("T5", 200, 1300))

    def test_rejected_positions_change_nothing(self):
        self.simulation.build_tower("T1")
        cases = {"B": TowerPlacementError,       # the base is not a candidate
                 "T1": TowerPlacementError,      # a tower already stands there
                 "ZZ": VertexNotFoundError}      # it does not exist
        for vertex_id, error in cases.items():
            with self.subTest(vertex_id=vertex_id), self.assertRaises(error):
                self.simulation.build_tower(vertex_id)
        self.assertEqual(ids(self.simulation.get_towers()), ["T1"])
        self.assertEqual(self.simulation.get_budget().get_available(), 1300)

    def test_the_limit_k_is_respected(self):
        for tower_id in ("T1", "T2", "T3", "T4"):  # K = 4
            self.simulation.build_tower(tower_id)
        with self.assertRaises(TowerPlacementError):
            self.simulation.build_tower("T5")
        self.assertEqual(len(self.simulation.get_towers()), 4)
        self.assertEqual(self.simulation.get_budget().get_available(), 700)

    def test_insufficient_budget_changes_nothing(self):
        simulation = complete_simulation(initial_budget=150)
        log_size = len(simulation.get_log())
        with self.assertRaises(InsufficientBudgetError):
            simulation.build_tower("T1")
        self.assertEqual(simulation.get_towers(), [])
        self.assertEqual(simulation.get_budget().get_available(), 150)
        self.assertEqual(len(simulation.get_log()), log_size)

    def test_towers_can_be_built_while_running_but_not_after_the_end(self):
        self.simulation.start()
        self.simulation.advance(3)
        self.simulation.build_tower("T3")
        self.assertEqual(self.simulation.get_log()[-1].time, 3)
        self.assertIn("T3", self.simulation.get_suggested_tower_ids())
        # Nobody defends: the first wave reaches the exit at 22.5 s.
        entries = self.simulation.advance(60)
        self.assertEqual(self.simulation.get_status(), SimulationStatus.DEFEAT)
        self.assertNotIn(LogKind.WAVE_DEFEATED, kinds_of(entries))
        with self.assertRaises(SimulationStateError):
            self.simulation.build_tower("T4")
        self.assertEqual(ids(self.simulation.get_towers()), ["T3"])


if __name__ == "__main__":
    unittest.main()
