import json
import pathlib
import unittest

from backend.core.simulacion.simulation_status import SimulationStatus
from backend.core.tropa.soldier_type import SoldierType
from backend.domain.simulation_errors import SimulationNotCreatedError
from backend.repository.scenario_repository import ScenarioRepository
from backend.repository.simulation_repository import SimulationRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.schemas.simulation_state_schema import SimulationStateResponse
from backend.service.scenario.scenario import ScenarioService
from backend.service.simulation.simulation import SimulationService

SCENARIOS_DIR = pathlib.Path(__file__).resolve().parents[2] / "scenarios"


class SimulationServiceTests(unittest.TestCase):
    """Full confrontation over the complete example scenario."""

    def setUp(self):
        """Load ejemplo-completo.json and create the service."""
        self.scenarios = ScenarioRepository()
        data = json.loads((SCENARIOS_DIR / "ejemplo-completo.json").read_text(encoding="utf-8"))
        ScenarioService(self.scenarios).load(ScenarioPayload.model_validate(data))
        self.service = SimulationService(self.scenarios, SimulationRepository())

    def test_requires_a_created_simulation(self):
        with self.assertRaises(SimulationNotCreatedError):
            self.service.get()

    def test_loading_another_scenario_invalidates_the_simulation(self):
        self.service.create()
        data = json.loads((SCENARIOS_DIR / "ejemplo-minimo.json").read_text(encoding="utf-8"))
        ScenarioService(self.scenarios).load(ScenarioPayload.model_validate(data))
        with self.assertRaises(SimulationNotCreatedError):
            self.service.get()

    def test_create_builds_towers_and_convoy_from_the_scenario(self):
        simulation = self.service.create()
        self.assertEqual([t.get_id() for t in simulation.get_towers()], ["T1", "T3", "T2", "T4"])
        self.assertEqual(len(simulation.get_convoy().get_units()), 11)
        self.assertEqual(simulation.get_combat_interval(), 0.1)
        self.assertEqual(simulation.get_status(), SimulationStatus.SETUP)

    def test_runs_until_a_result(self):
        self.service.create()
        for tower_id in ("T1", "T3", "T2", "T4"):
            self.service.place_soldier(tower_id, SoldierType.ARTILLERY)
            self.service.place_soldier(tower_id, SoldierType.SNIPER)
        self.service.start()
        simulation, entries = self.service.advance(60)
        while not simulation.get_status().is_finished:
            simulation, more = self.service.advance(60)
            entries.extend(more)
        self.assertTrue(simulation.get_status().is_finished)
        self.assertEqual(entries[-1].kind.value, "finished")
        state = SimulationStateResponse.from_entity(simulation, entries)  # serializable
        self.assertEqual(state.status, simulation.get_status().value)
        self.assertEqual(len(state.towers), 4)


if __name__ == "__main__":
    unittest.main()
