import json
import pathlib
import unittest

from backend.core.arista.GE.travel_mode import TravelMode
from backend.core.simulacion.simulation_status import SimulationStatus
from backend.core.tropa.soldier_type import SoldierType
from backend.domain.simulation_errors import SimulationNotCreatedError
from backend.repository.scenario_repository import ScenarioRepository
from backend.repository.simulation_repository import SimulationRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.schemas.simulation_state_schema import SimulationStateResponse
from backend.service.scenario.scenario import ScenarioService
from backend.service.simulation.simulation import SimulationService
from backend.tests.support import build_towers, fund_towers

SCENARIOS_DIR = pathlib.Path(__file__).resolve().parents[2] / "scenarios"


class SimulationServiceTests(unittest.TestCase):
    """Full confrontation over the complete example scenario."""

    def setUp(self):
        """Load ejemplo-completo.json (with money for its 4 towers) and create the service."""
        self.scenarios = ScenarioRepository()
        data = fund_towers(json.loads((SCENARIOS_DIR / "ejemplo-completo.json").read_text(encoding="utf-8")))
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

    def test_create_prepares_the_first_wave_and_no_towers(self):
        simulation = self.service.create()
        self.assertEqual(simulation.get_towers(), [])
        self.assertEqual(simulation.get_suggested_tower_ids(), ["T1", "T3", "T2", "T4"])
        self.assertEqual(simulation.get_convoy().get_wave(), 1)
        self.assertEqual(len(simulation.get_convoy().get_units()), 5)  # 5 robots
        self.assertEqual(simulation.get_fleet().get_helicopters().all(), [])
        self.assertEqual(simulation.get_combat_schedule().get_interval(), 0.1)
        self.assertEqual(simulation.get_status(), SimulationStatus.SETUP)

    def test_state_shows_cadence_cooldown_range_and_transports(self):
        build_towers(self.service.create())
        for soldier_type in (SoldierType.INFANTRY, SoldierType.SNIPER,
                             SoldierType.ARTILLERY, SoldierType.SNIPER):
            self.service.recruit(soldier_type)  # 1200 of 1500
        # T1 (14, 26) is near IN (4, 34); B -> T1 by motorcycle is e19, 5 s.
        self.service.order_transport("B", "T1", TravelMode.MOTO, ["infantry-01", "sniper-01"])
        self.service.order_transport("B", "T1", TravelMode.MOTO, ["artillery-01"])
        # T4 (74, 24) is far: B-P1-P2-P3-T4 by motorcycle takes 13 s.
        self.service.order_transport("B", "T4", TravelMode.MOTO, ["sniper-02"])
        self.service.start()
        # They arrive at 5; at 5.1 the artillery wipes out wave 1 (5 robots) and
        # wave 2 leaves IN at once; at 5.2 the sniper shoots at wave 2.
        simulation, entries = self.service.advance(5.2)
        state = SimulationStateResponse.from_entity(simulation, entries)
        towers = {tower.id: tower for tower in state.towers}

        self.assertGreater(state.rewards, 0)  # the artillery already destroyed machines
        self.assertEqual(state.budget.available, 300 + state.rewards)  # 1500 - 1200 + rewards
        near = {soldier.type: soldier for soldier in towers["T1"].soldiers}
        self.assertEqual([near[t].attack_period for t in ("infantry", "sniper", "artillery")], [1, 2, 5])
        self.assertEqual([near[t].in_range for t in ("infantry", "sniper", "artillery")], [False, True, True])
        self.assertAlmostEqual(near["sniper"].ready_in, 2)      # just fired, next in 2 s
        self.assertEqual(near["infantry"].ready_in, 0)          # out of range, never fired

        # The far sniper is still on its way: a reservation, a trip, no soldier.
        self.assertEqual((towers["T4"].soldiers, towers["T4"].reservations), ([], ["sniper-02"]))
        [trip] = state.trips
        self.assertEqual((trip.unit_ids, trip.status, trip.arrival_time), (["sniper-02"], "moving", 13))
        self.assertEqual(trip.purpose, "transport")
        roster = {soldier.id: soldier for soldier in state.soldiers}
        self.assertEqual((roster["sniper-02"].status, roster["sniper-02"].trip_id), ("in_transit", trip.id))
        self.assertEqual(roster["sniper-01"].location_id, "T1")

    def test_runs_until_a_result(self):
        build_towers(self.service.create())
        for _ in range(3):
            self.service.recruit(SoldierType.ARTILLERY)  # the whole budget
        for index, tower_id in enumerate(("T1", "T2", "T3"), start=1):
            self.service.order_transport("B", tower_id, TravelMode.MOTO, [f"artillery-0{index}"])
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
