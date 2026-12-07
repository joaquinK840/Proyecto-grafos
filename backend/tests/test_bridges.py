import unittest

from backend.core.arista.GE.funciones.apply_crossing_wear import apply_crossing_wear
from backend.core.arista.GE.travel_mode import TravelMode
from backend.core.ingeniero.engineer_status import EngineerStatus
from backend.core.presupuesto.budget_errors import InsufficientBudgetError
from backend.core.simulacion.funciones.on_bridge_destroyed import on_bridge_destroyed
from backend.core.simulacion.log_kind import LogKind
from backend.core.traslado.trip_status import TripStatus
from backend.core.tropa.soldier_status import SoldierStatus
from backend.core.tropa.soldier_type import SoldierType
from backend.repository.scenario_repository import ScenarioRepository
from backend.schemas.simulation_state_schema import SimulationStateResponse
from backend.service.simulation.simulation import SimulationService
from backend.tests.support import (build_towers, create_with_towers, find_edge, fund_towers, kinds_of,
                                   read_scenario, simulation_service)

FOOT, MOTO = TravelMode.FOOT, TravelMode.MOTO
# Soldiers only travel to built towers: besides the plan (T1, T3, T2, T4) the
# bridge tests need T6 (behind the bridge e16) and T7 (behind T6).
BRIDGE_TOWERS = ("T1", "T3", "T2", "T4", "T6", "T7")


def slow_convoy_service(scenarios: ScenarioRepository = None) -> SimulationService:
    """ejemplo-completo.json with a convoy 100 times slower.

    GE (bridges, times, base) is untouched; the convoy only needs to stay
    far from the exit so the games below are not ended by a defeat at 22.5 s.
    Parameters: rebuild time 20 s, crews of 2, engineers cost 100, K = 6; the
    budget pays the 6 towers of ``BRIDGE_TOWERS`` and keeps 1500 free.

    Receives:
        scenarios: repository to load into (a new one by default).
    Returns:
        SimulationService: service over that repository.
    """
    data = read_scenario()
    for corridor in data["gm"]["edges"]:
        corridor["speed"] /= 100
    data["parameters"]["tower_limit"] = len(BRIDGE_TOWERS)
    return simulation_service(fund_towers(data), scenarios)


class BridgeTestCase(unittest.TestCase):
    """New confrontation over the slow-convoy scenario."""

    def setUp(self):
        self.service = slow_convoy_service()
        self.simulation = build_towers(self.service.create(), BRIDGE_TOWERS)

    def edge(self, edge_id: str):
        """Return a GE edge of this confrontation by id."""
        return find_edge(self.simulation.get_elevated(), edge_id)

    def destroy(self, edge_id: str):
        """Wear a bridge down to zero and react as if it had just fallen."""
        bridge = self.edge(edge_id)
        while not bridge.is_destroyed():
            bridge.wear_down()
        on_bridge_destroyed(self.simulation, bridge, None, self.simulation.get_time())
        return bridge

    def soldiers(self, amount: int) -> list:
        """Buy infantry soldiers and return their ids."""
        return [self.simulation.recruit_soldier(SoldierType.INFANTRY).get_id() for _ in range(amount)]

    def entries(self, kind: LogKind) -> list:
        """Return the log entries of a kind."""
        return [entry for entry in self.simulation.get_log() if entry.kind is kind]


class WearTests(BridgeTestCase):
    """Point 8: motorcycles wear bridges when they finish crossing them."""

    def test_wear_rule(self):
        bridge, path = self.edge("e16"), self.edge("e01")
        self.assertFalse(apply_crossing_wear(bridge, FOOT))  # walking never wears
        self.assertFalse(apply_crossing_wear(path, MOTO))    # paths never wear
        self.assertEqual(bridge.get_current_resistance(), 2)
        self.assertFalse(apply_crossing_wear(bridge, MOTO))  # 2 -> 1
        self.assertTrue(apply_crossing_wear(bridge, MOTO))   # 1 -> 0: destroyed now
        self.assertFalse(apply_crossing_wear(bridge, MOTO))  # already down: no more wear
        self.assertEqual(bridge.get_current_resistance(), 0)

    def test_motorcycle_wears_once_and_walking_does_not(self):
        moto, foot = self.soldiers(2)
        self.simulation.order_transport("B", "T2", MOTO, [moto])  # B-P1-T2, e06 ends at 6 s
        self.simulation.order_transport("B", "T2", FOOT, [foot])  # e06 on foot ends at 14 s
        self.simulation.start()
        self.simulation.advance(6)
        self.assertEqual(self.edge("e06").get_current_resistance(), 3)
        self.simulation.advance(8)
        self.assertEqual(self.edge("e06").get_current_resistance(), 3)

    def test_crossings_already_started_finish_and_only_the_fall_is_recorded(self):
        ids = self.soldiers(4)
        # T6 holds 3 soldiers, so the last one goes on to T7; without e18 and
        # e20 its only motorcycle route also crosses e16 (then T6-T7, 13 -> 18 s).
        self.edge("e18").disable()
        self.edge("e20").disable()
        # Three motorcycles cross e16 (T3-T6, resistance 2) together: 10 -> 13 s.
        self.simulation.order_transport("B", "T6", MOTO, ids[:2])  # two riders, one wear
        self.simulation.order_transport("B", "T6", MOTO, [ids[2]])
        self.simulation.order_transport("B", "T7", MOTO, [ids[3]])
        self.simulation.start()
        self.simulation.advance(13)
        self.assertTrue(self.edge("e16").is_destroyed())
        self.assertEqual(len(self.entries(LogKind.BRIDGE_DESTROYED)), 1)
        self.assertEqual(self.entries(LogKind.BRIDGE_DESTROYED)[0].data["trip_id"], "trip-02")
        self.simulation.advance(5)
        places = [self.simulation.get_soldiers().find(i).get_location_id() for i in ids]
        self.assertEqual(places, ["T6", "T6", "T6", "T7"])  # every crossing finished
        self.assertEqual(self.simulation.get_repairs().queued_bridges(), [self.edge("e16")])

    def test_destroyed_bridge_leaves_the_searches(self):
        [soldier] = self.soldiers(1)
        self.destroy("e06")
        trip = self.simulation.order_transport("B", "T2", MOTO, [soldier])
        self.assertNotIn("e06", [e.get_id() for e in trip.get_remaining_edges()] +
                         [trip.get_edge().get_id()])


class RepairTests(BridgeTestCase):
    """Engineers repair destroyed bridges automatically, in order of arrival."""

    def test_engineer_purchase(self):
        engineer = self.simulation.recruit_engineer()
        self.assertEqual((engineer.get_id(), engineer.get_status()), ("engineer-01", EngineerStatus.AT_BASE))
        self.assertEqual(self.simulation.get_budget().get_available(), 1400)
        for _ in range(13):
            self.simulation.recruit_engineer()  # 1400 -> 100
        self.simulation.recruit_engineer()  # exactly the last 100
        with self.assertRaises(InsufficientBudgetError):
            self.simulation.recruit_engineer()
        self.assertEqual((len(self.simulation.get_repairs().get_engineers().all()), self.simulation.get_budget().get_available()),
                         (15, 0))
        self.assertEqual(self.simulation.get_repairs().get_engineers().all()[-1].get_id(), "engineer-15")  # no id wasted

    def test_waits_for_the_missing_engineers_then_repairs_and_returns(self):
        self.simulation.start()
        self.destroy("e16")  # T3-T6, max 2
        self.assertEqual(self.entries(LogKind.REPAIR_WAITING)[-1].data["missing"], 2)
        self.simulation.recruit_engineer()
        self.assertEqual(self.entries(LogKind.REPAIR_WAITING)[-1].data["missing"], 1)
        state = SimulationStateResponse.from_entity(self.simulation)
        self.assertEqual(state.repairs.engineers_missing, 1)

        self.simulation.recruit_engineer()  # the crew leaves at once
        [dispatched] = self.entries(LogKind.REPAIR_DISPATCHED)
        # Walking B-P1-P2-T3 takes 22 s; T6 would need 36 s (e16 is down).
        self.assertEqual((dispatched.data["site"], dispatched.data["arrival_time"]), ("T3", 22))
        self.assertEqual(SimulationStateResponse.from_entity(self.simulation).repairs.engineers_missing, 0)

        self.simulation.advance(22)  # work starts on arrival
        [started] = self.entries(LogKind.REPAIR_STARTED)
        self.assertEqual(started.data["rebuild_at"], 42)  # + 20 s of work
        self.assertTrue(all(e.get_status() is EngineerStatus.REPAIRING for e in self.simulation.get_repairs().get_engineers().all()))
        bridge = SimulationStateResponse.from_entity(self.simulation).bridges
        e16 = next(b for b in bridge if b.id == "e16")
        self.assertEqual((e16.repair_status, e16.rebuild_at, e16.queue_position), ("repairing", 42, None))

        self.simulation.advance(20)
        self.assertEqual(self.edge("e16").get_current_resistance(), 2)
        self.assertTrue(self.edge("e16").is_available())
        self.simulation.advance(22)  # walk back T3 -> B
        self.assertEqual(kinds_of(self.simulation.get_log())[-1], LogKind.ENGINEERS_RETURNED)
        self.assertTrue(all(e.is_available() for e in self.simulation.get_repairs().get_engineers().all()))
        self.assertEqual(self.simulation.get_repairs().get_jobs().all(), [])

    def test_queue_is_first_in_first_out(self):
        self.destroy("e08")  # P3-T4, falls first
        self.destroy("e16")
        self.simulation.recruit_engineer()
        self.simulation.recruit_engineer()
        self.assertEqual([job.get_bridge().get_id() for job in self.simulation.get_repairs().get_jobs().all()], ["e08"])
        self.assertEqual(self.simulation.get_repairs().queued_bridges(), [self.edge("e16")])
        self.simulation.start()
        # e08: walk to P3 25 s + 20 s of work + walk back 25 s = 70 s.
        self.simulation.advance(70)
        self.assertEqual([job.get_bridge().get_id() for job in self.simulation.get_repairs().get_jobs().all()], ["e16"])
        dispatched = self.entries(LogKind.REPAIR_DISPATCHED)
        self.assertEqual([(e.time, e.data["bridge_id"]) for e in dispatched], [(0, "e08"), (70, "e16")])

    def test_an_unreachable_bridge_keeps_its_turn_without_blocking(self):
        self.edge("e04").disable()  # P3-H1
        self.edge("e17").disable()  # T6-T7: H1 and T7 cannot be reached on foot
        self.destroy("e20")  # H1-T7
        self.destroy("e16")
        self.simulation.recruit_engineer()
        self.simulation.recruit_engineer()
        self.assertEqual([job.get_bridge().get_id() for job in self.simulation.get_repairs().get_jobs().all()], ["e16"])
        self.assertEqual(self.simulation.get_repairs().queued_bridges(), [self.edge("e20")])

    def test_rebuild_restores_the_maximum_resistance(self):
        self.assertEqual(self.edge("e20").get_current_resistance(), 2)  # starts below its max 3
        self.simulation.recruit_engineer()
        self.simulation.recruit_engineer()
        self.simulation.start()
        self.destroy("e20")  # site H1: B-P1-P2-P3-H1 on foot, 33 s
        self.simulation.advance(53)
        self.assertEqual(self.edge("e20").get_current_resistance(), 3)

    def test_stalled_soldiers_resume_when_the_bridge_is_rebuilt(self):
        self.edge("e15").disable()  # H2-T6
        self.edge("e17").disable()  # T7-T6: now T6 only hangs from e16
        [soldier] = self.soldiers(1)
        trip = self.simulation.order_transport("B", "T6", FOOT, [soldier])  # B-P1-P2-T3-T6
        self.simulation.recruit_engineer()
        self.simulation.recruit_engineer()
        self.simulation.start()
        self.simulation.advance(1)
        self.destroy("e16")  # crew leaves at 1 s, reaches T3 at 23 s, rebuilt at 43 s
        self.simulation.advance(5)  # the soldier reaches P1 at 6 s: no route left
        self.assertEqual(trip.get_status(), TripStatus.STALLED)
        self.simulation.advance(37)  # 43 s
        resumed = self.entries(LogKind.TRANSPORT_RESUMED)
        self.assertEqual([(e.time, e.data["trip_id"]) for e in resumed], [(43, trip.get_id())])
        self.simulation.advance(25)  # P1-P2 9 + P2-T3 7 + T3-T6 9
        self.assertEqual((self.simulation.get_soldiers().find(soldier).get_status(),
                          self.simulation.get_soldiers().find(soldier).get_location_id()),
                         (SoldierStatus.IN_TOWER, "T6"))


class IsolationTests(unittest.TestCase):
    """Each confrontation has its own GE: the loaded scenario never changes."""

    def test_bridges_of_a_game_do_not_touch_the_scenario(self):
        scenarios = ScenarioRepository()
        service = slow_convoy_service(scenarios)
        simulation = service.create()
        scenario_ge = scenarios.get_current().get_ge()
        self.assertIsNot(simulation.get_elevated(), scenario_ge)
        played = next(e for e in simulation.get_elevated().get_edges() if e.get_id() == "e16")
        played.wear_down()
        played.wear_down()
        original = next(e for e in scenario_ge.get_edges() if e.get_id() == "e16")
        self.assertEqual(original.get_current_resistance(), 2)
        restarted = create_with_towers(service)
        fresh = next(e for e in restarted.get_elevated().get_edges() if e.get_id() == "e16")
        self.assertEqual(fresh.get_current_resistance(), 2)
        # The towers stand on the vertices of the game copy.
        tower = restarted.get_towers()[0]
        self.assertIs(tower.get_vertex(), restarted.get_elevated().get_vertex(tower.get_id()))


if __name__ == "__main__":
    unittest.main()
