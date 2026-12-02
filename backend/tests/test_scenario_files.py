import json
import pathlib
import unittest

from backend.repository.scenario_repository import ScenarioRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.service.elevated_graph.elevated_graph import ElevatedGraphService
from backend.service.scenario.scenario import ScenarioService

SCENARIOS_DIR = pathlib.Path(__file__).resolve().parents[2] / "scenarios"


class ScenarioFilesTests(unittest.TestCase):
    """Every JSON in ``scenarios/`` must load and support the tower planning."""

    def test_every_scenario_file_loads(self):
        files = sorted(SCENARIOS_DIR.glob("*.json"))
        self.assertTrue(files, "the scenarios folder has no JSON files")
        for path in files:
            with self.subTest(scenario=path.name):
                repository = ScenarioRepository()
                payload = ScenarioPayload.model_validate(json.loads(path.read_text(encoding="utf-8")))
                ScenarioService(repository).load(payload)
                plan = ElevatedGraphService(repository).plan_towers()
                self.assertGreater(len(plan.get_towers()), 0)

    def test_complete_scenario_shows_the_key_rules(self):
        path = SCENARIOS_DIR / "ejemplo-completo.json"
        repository = ScenarioRepository()
        payload = ScenarioPayload.model_validate(json.loads(path.read_text(encoding="utf-8")))
        ScenarioService(repository).load(payload)
        service = ElevatedGraphService(repository)

        tree = service.spanning_tree()
        self.assertFalse(tree.contains("X1"))  # isolated candidate
        plan = service.plan_towers()
        order = [tower.vertex.get_id() for tower in plan.get_towers()]
        self.assertEqual(order[:2], ["T1", "T3"])  # equal S(p): lower D_T wins
        self.assertEqual(len(order), 4)  # stops at K
        self.assertLess(plan.get_coverage_ratio(), 1)


if __name__ == "__main__":
    unittest.main()
