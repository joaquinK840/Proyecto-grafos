import json
import pathlib
import unittest

from backend.core.helicoptero.helicopter_errors import HelicopterLimitError
from backend.core.presupuesto.budget_errors import InsufficientBudgetError
from backend.core.simulacion.log_kind import LogKind
from backend.core.tropa.soldier_type import SoldierType
from backend.repository.scenario_repository import ScenarioRepository
from backend.repository.simulation_repository import SimulationRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.schemas.simulation_state_schema import SimulationStateResponse
from backend.service.scenario.scenario import ScenarioService
from backend.service.simulation.simulation import SimulationService


SCENARIOS_DIR = pathlib.Path(__file__).resolve().parents[2] / "scenarios"


def build_service(**parameter_overrides):
    scenario_path = SCENARIOS_DIR / "ejemplo-completo.json"
    data = json.loads(scenario_path.read_text(encoding="utf-8"))
    data["parameters"].update(parameter_overrides)
    scenarios = ScenarioRepository()
    ScenarioService(scenarios).load(ScenarioPayload.model_validate(data))
    return SimulationService(scenarios, SimulationRepository())


class HelicopterPurchaseTests(unittest.TestCase):
    def test_simulation_starts_without_helicopters_and_purchase_uses_scenario_settings(self):
        service = build_service(
            initial_budget=500,
            helicopter_count=2,
            helicopter_purchase_cost=100,
            helicopter_speed=15,
            helicopter_cost=30,
            helicopter_max_uses=4,
        )
        simulation = service.create()

        self.assertEqual(simulation.get_helicopters(), [])
        state = SimulationStateResponse.from_entity(simulation)
        self.assertEqual(state.helicopter_settings.max_count, 2)
        self.assertEqual(state.helicopter_settings.purchase_cost, 100)

        simulation, entries = service.recruit_helicopter()
        helicopter = simulation.get_helicopters()[0]
        self.assertEqual(helicopter.get_id(), "helicopter-01")
        self.assertEqual(helicopter.get_position().get_id(), "B")
        self.assertEqual(helicopter.get_speed(), 15)
        self.assertEqual(helicopter.get_cost(), 30)
        self.assertEqual(helicopter.get_max_uses(), 4)
        self.assertEqual(simulation.get_budget().get_available(), 400)
        self.assertEqual(entries[0].kind, LogKind.HELICOPTER_RECRUITED)

    def test_purchase_rejects_insufficient_budget_without_charging_or_creating_helicopter(self):
        service = build_service(
            initial_budget=99,
            helicopter_count=1,
            helicopter_purchase_cost=100,
        )
        simulation = service.create()

        with self.assertRaises(InsufficientBudgetError):
            service.recruit_helicopter()

        self.assertEqual(simulation.get_helicopters(), [])
        self.assertEqual(simulation.get_budget().get_available(), 99)
        self.assertEqual(simulation.get_log(), [])

    def test_purchase_limit_rejects_additional_helicopters_without_charging(self):
        service = build_service(
            initial_budget=500,
            helicopter_count=1,
            helicopter_purchase_cost=100,
        )
        simulation = service.create()
        service.recruit_helicopter()

        with self.assertRaises(HelicopterLimitError):
            service.recruit_helicopter()

        self.assertEqual([item.get_id() for item in simulation.get_helicopters()], ["helicopter-01"])
        self.assertEqual(simulation.get_budget().get_available(), 400)
        self.assertEqual(len(simulation.get_log()), 1)

    def test_purchase_prices_are_loaded_from_scenario_parameters(self):
        service = build_service(
            initial_budget=1000,
            infantry_cost=75,
            sniper_cost=250,
            artillery_cost=450,
            engineer_cost=120,
            helicopter_purchase_cost=150,
            helicopter_cost=80,
        )
        simulation = service.create()

        service.recruit(SoldierType.SNIPER)
        service.recruit_engineer()
        service.recruit_helicopter()

        state = SimulationStateResponse.from_entity(simulation)
        self.assertEqual(state.budget.available, 480)
        self.assertEqual(state.soldier_purchase_costs.sniper, 250)
        self.assertEqual(state.repairs.engineer_cost, 120)
        self.assertEqual(state.helicopter_settings.purchase_cost, 150)
        self.assertEqual(state.helicopter_settings.flight_cost, 80)


if __name__ == "__main__":
    unittest.main()
