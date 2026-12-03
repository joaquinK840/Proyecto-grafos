import json
import pathlib
import unittest

from backend.core.arista.GE.travel_mode import TravelMode
from backend.core.simulacion.log_kind import LogKind
from backend.core.traslado.funciones.find_ground_route import find_ground_route
from backend.core.traslado.transport_errors import TransportRejectedError
from backend.core.traslado.trip_status import TripStatus
from backend.core.tropa.soldier_status import SoldierStatus
from backend.core.tropa.soldier_type import SoldierType
from backend.repository.scenario_repository import ScenarioRepository
from backend.repository.simulation_repository import SimulationRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.service.scenario.scenario import ScenarioService
from backend.service.simulation.simulation import SimulationService

SCENARIOS_DIR = pathlib.Path(__file__).resolve().parents[2] / "scenarios"
FOOT, MOTO = TravelMode.FOOT, TravelMode.MOTO


def complete_simulation():
    """New confrontation over ejemplo-completo.json (towers T1, T3, T2, T4; budget 1500)."""
    scenarios = ScenarioRepository()
    data = json.loads((SCENARIOS_DIR / "ejemplo-completo.json").read_text(encoding="utf-8"))
    ScenarioService(scenarios).load(ScenarioPayload.model_validate(data))
    return SimulationService(scenarios, SimulationRepository()).create()


def kinds_of(entries) -> list:
    """Return the kinds of some log entries."""
    return [entry.kind for entry in entries]


class GroundRouteTests(unittest.TestCase):
    """The route depends on the mode: each edge allows foot, moto or both."""

    def setUp(self):
        self.elevated = complete_simulation().get_elevated()

    def route_ids(self, origin, destination, mode):
        """Edge ids of the fastest route for a mode."""
        return [edge.get_id() for edge in find_ground_route(self.elevated, origin, destination, mode).edges]

    def test_foot_only_and_moto_only_edges(self):
        self.assertEqual(self.route_ids("T1", "T2", FOOT), ["e09"])          # e09 only on foot
        self.assertEqual(self.route_ids("T1", "T2", MOTO), ["e05", "e06"])   # 4 + 3 s
        self.assertEqual(self.route_ids("T4", "T7", MOTO), ["e18"])          # e18 only by moto
        self.assertNotIn("e18", self.route_ids("T4", "T7", FOOT))

    def test_unavailable_edges_are_not_used(self):
        bridge = next(edge for edge in self.elevated.get_edges() if edge.get_id() == "e06")
        bridge.disable()
        self.assertNotIn("e06", self.route_ids("B", "T2", MOTO))

    def test_isolated_position_has_no_route(self):
        self.assertIsNone(find_ground_route(self.elevated, "B", "X1", FOOT))


class TransportRequestTests(unittest.TestCase):
    """Every check runs before accepting; a rejection changes nothing (point 7)."""

    def setUp(self):
        self.simulation = complete_simulation()
        for _ in range(4):
            self.simulation.recruit_soldier(SoldierType.INFANTRY)  # 400 of 1500

    def snapshot(self):
        """Everything a rejected request must leave untouched."""
        simulation = self.simulation
        return (
            simulation.get_budget().get_available(),
            [(s.get_id(), s.get_status(), s.get_location_id()) for s in simulation.get_soldiers()],
            [(t.get_id(), t.get_reservations(), len(t.get_occupants())) for t in simulation.get_towers()],
            len(simulation.get_trips()), len(simulation.get_log()), simulation.get_clock().pending(),
        )

    def assert_rejected(self, *request):
        """The request fails with TransportRejectedError and nothing changes."""
        before = self.snapshot()
        with self.assertRaises(TransportRejectedError):
            self.simulation.order_transport(*request)
        self.assertEqual(self.snapshot(), before)

    def test_soldiers_per_mode(self):
        self.assert_rejected("B", "T1", FOOT, ["infantry-01", "infantry-02"])
        self.assert_rejected("B", "T1", MOTO, ["infantry-01", "infantry-02", "infantry-03"])
        self.assert_rejected("B", "T1", MOTO, [])
        self.assert_rejected("B", "T1", MOTO, ["infantry-01", "infantry-01"])
        trip = self.simulation.order_transport("B", "T1", MOTO, ["infantry-01", "infantry-02"])
        self.assertEqual(len(trip.get_units()), 2)

    def test_origin_destination_and_route(self):
        self.assert_rejected("B", "ZZ", FOOT, ["infantry-01"])     # destination does not exist
        self.assert_rejected("QQ", "T1", FOOT, ["infantry-01"])    # origin does not exist
        self.assert_rejected("B", "B", FOOT, ["infantry-01"])      # same position
        self.assert_rejected("B", "X1", FOOT, ["infantry-01"])     # no route
        self.assert_rejected("P1", "T1", FOOT, ["infantry-01"])    # soldier is not at P1
        self.assert_rejected("B", "T1", FOOT, ["ghost-01"])        # unknown soldier

    def test_capacity_counts_reservations(self):
        self.simulation.order_transport("B", "T1", MOTO, ["infantry-01", "infantry-02"])
        self.simulation.order_transport("B", "T1", FOOT, ["infantry-03"])
        tower = self.simulation.find_tower("T1")
        self.assertEqual((tower.get_occupants(), tower.free_capacity()), ([], 0))
        self.assert_rejected("B", "T1", FOOT, ["infantry-04"])  # 0 occupants + 3 reservations

    def test_a_soldier_in_transit_is_not_available(self):
        self.simulation.order_transport("B", "P1", FOOT, ["infantry-01"])
        self.assert_rejected("B", "T1", FOOT, ["infantry-01"])

    def test_order_records_route_and_estimated_arrival(self):
        self.simulation.order_transport("B", "T2", FOOT, ["infantry-01"])
        entry = self.simulation.get_log()[-1]
        self.assertEqual(entry.kind, LogKind.TRANSPORT_ORDERED)
        self.assertEqual((entry.data["route"], entry.data["arrival_time"]), (["B", "P1", "T2"], 14))
        self.assertTrue(entry.data["tower_reserved"])


class TransportFlowTests(unittest.TestCase):
    """Movement on the logical clock: transit, arrival, rerouting and stops."""

    def setUp(self):
        self.simulation = complete_simulation()

    def test_soldiers_in_transit_do_not_attack_and_attack_after_arriving(self):
        soldier = self.simulation.recruit_soldier(SoldierType.ARTILLERY)
        self.simulation.order_transport("B", "T1", MOTO, [soldier.get_id()])  # e19, 5 s
        self.simulation.start()
        entries = self.simulation.advance(5.0)
        self.assertNotIn(LogKind.ATTACK, kinds_of(entries))
        self.assertEqual(kinds_of(entries)[-1], LogKind.TRANSPORT_COMPLETED)
        self.assertEqual((soldier.get_status(), soldier.get_arrived_at()), (SoldierStatus.IN_TOWER, 5.0))
        self.assertEqual(self.simulation.find_tower("T1").get_reservations(), [])  # reservation used
        entries = self.simulation.advance(0.1)
        attacks = [entry for entry in entries if entry.kind is LogKind.ATTACK]
        self.assertEqual([(a.time, a.data["soldier_id"]) for a in attacks], [(5.1, soldier.get_id())])

    def test_leaving_a_tower_stops_attacking_and_frees_the_place(self):
        soldier = self.simulation.recruit_soldier(SoldierType.INFANTRY)
        self.simulation.order_transport("B", "T1", MOTO, [soldier.get_id()])
        self.simulation.start()
        self.simulation.advance(5.0)
        self.simulation.order_transport("T1", "B", MOTO, [soldier.get_id()])
        tower = self.simulation.find_tower("T1")
        self.assertEqual((tower.get_occupants(), tower.free_capacity()), ([], 3))
        self.assertEqual(soldier.get_status(), SoldierStatus.IN_TRANSIT)
        self.assertEqual(self.simulation.get_log()[-1].data["left_towers"], ["T1"])
        entries = self.simulation.advance(5.0)
        self.assertNotIn(LogKind.ATTACK, kinds_of(entries))
        self.assertEqual((soldier.get_status(), soldier.get_location_id()), (SoldierStatus.AT_BASE, "B"))

    def test_position_is_interpolated_on_the_edge(self):
        soldier = self.simulation.recruit_soldier(SoldierType.INFANTRY)
        trip = self.simulation.order_transport("B", "T1", MOTO, [soldier.get_id()])
        self.simulation.start()
        self.simulation.advance(2.5)  # half of e19: B (8, 6) -> T1 (14, 26)
        self.assertEqual(trip.position(self.simulation.get_time()), (11, 16))

    def test_stop_at_a_position_and_leave_from_it(self):
        soldier = self.simulation.recruit_soldier(SoldierType.INFANTRY)
        self.simulation.order_transport("B", "P1", FOOT, [soldier.get_id()])  # 6 s
        self.simulation.start()
        self.simulation.advance(6)
        self.assertEqual((soldier.get_status(), soldier.get_location_id()), (SoldierStatus.AT_POSITION, "P1"))
        self.assertEqual(self.simulation.get_trips(), [])
        trip = self.simulation.order_transport("P1", "T1", FOOT, [soldier.get_id()])
        self.assertEqual(trip.get_route_ids(), ["P1", "T1"])

    def test_reroutes_from_the_next_vertex_when_an_edge_falls(self):
        soldier = self.simulation.recruit_soldier(SoldierType.INFANTRY)
        trip = self.simulation.order_transport("B", "T2", FOOT, [soldier.get_id()])  # B-P1-T2
        self.simulation.start()
        self.simulation.advance(1)
        self.edge("e06").disable()  # the bridge P1-T2, not entered yet
        entries = self.simulation.advance(5)  # reaches P1 at 6
        rerouted = [entry for entry in entries if entry.kind is LogKind.TRANSPORT_REROUTED]
        self.assertEqual([(e.time, e.data["route"]) for e in rerouted], [(6, ["P1", "T1", "T2"])])
        self.assertEqual(trip.get_estimated_arrival(), 19)  # 6 + 7 (e05) + 6 (e09)
        self.simulation.advance(13)
        self.assertEqual(soldier.get_tower_id(), "T2")

    def test_an_edge_already_entered_is_completed(self):
        soldier = self.simulation.recruit_soldier(SoldierType.INFANTRY)
        self.simulation.order_transport("B", "T2", FOOT, [soldier.get_id()])
        self.simulation.start()
        self.simulation.advance(7)  # inside e06 since t = 6
        self.edge("e06").disable()
        self.simulation.advance(7)  # 6 + 8 = 14
        self.assertEqual(soldier.get_tower_id(), "T2")

    def test_stalls_without_route_and_resumes_when_connectivity_returns(self):
        soldier = self.simulation.recruit_soldier(SoldierType.INFANTRY)
        trip = self.simulation.order_transport("B", "T5", FOOT, [soldier.get_id()])  # B-T1-T5
        self.assertEqual(trip.get_route_ids(), ["B", "T1", "T5"])
        self.simulation.start()
        self.edge("e12").disable()  # T1-T5
        self.edge("e13").disable()  # T5-P4: T5 is now isolated
        entries = self.simulation.advance(12)  # reaches T1 at 12
        self.assertEqual(kinds_of(entries)[-1], LogKind.TRANSPORT_STALLED)
        self.assertEqual((trip.get_status(), trip.position(12)), (TripStatus.STALLED, (14, 26)))
        self.assertEqual(self.simulation.retry_stalled_trips(), [])  # still no route

        self.simulation.advance(1)
        self.edge("e12").enable()
        self.assertEqual(self.simulation.retry_stalled_trips(), [trip])
        self.assertEqual(self.simulation.get_log()[-1].kind, LogKind.TRANSPORT_RESUMED)
        self.assertEqual(trip.get_estimated_arrival(), 21)  # resumed at 13, e12 takes 8 s
        self.simulation.advance(8)  # (the undefended convoy only exits at 22.5)
        self.assertEqual((soldier.get_status(), soldier.get_location_id()), (SoldierStatus.AT_POSITION, "T5"))

    def edge(self, edge_id: str):
        """Return a GE edge of the scenario by id."""
        return next(e for e in self.simulation.get_elevated().get_edges() if e.get_id() == edge_id)


if __name__ == "__main__":
    unittest.main()
