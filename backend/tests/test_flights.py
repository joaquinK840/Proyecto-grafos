import math
import unittest
from backend.core.simulacion.log_kind import LogKind
from backend.core.simulacion.simulation_errors import SimulationStateError
from backend.core.arista.GE.travel_mode import TravelMode
from backend.core.tropa.soldier_type import SoldierType
from backend.core.vuelo.flight_status import FlightStatus
from backend.core.vuelo.flight_errors import FlightRejectedError
from backend.schemas.simulation_state_schema import SimulationStateResponse
from backend.tests.support import create_with_towers, fund_towers, kinds_of, read_scenario, simulation_service


def build_simulation(scenario_name="ejemplo-completo.json", **parameter_overrides):
    data = read_scenario(scenario_name)
    data["parameters"].update({
        "helicopter_count": 2,
        "helicopter_speed": 10,
        "helicopter_cost": 100,
        "helicopter_purchase_cost": 0,
        "helicopter_max_uses": 2,
    })
    data["parameters"].update(parameter_overrides)
    service = simulation_service(fund_towers(data))
    simulation = create_with_towers(service)
    for _ in range(data["parameters"]["helicopter_count"]):
        service.recruit_helicopter()
    return simulation


def recruit_infantry(simulation, count):
    return [
        simulation.recruit_soldier(SoldierType.INFANTRY)
        for _ in range(count)
    ]


class FlightAuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.simulation = build_simulation()
        self.soldiers = recruit_infantry(self.simulation, 5)

    def snapshot(self):
        simulation = self.simulation
        return (
            simulation.get_budget().get_available(),
            simulation.get_budget().get_reserved(),
            [
                (soldier.get_id(), soldier.get_status(), soldier.get_location_id())
                for soldier in simulation.get_soldiers()
            ],
            [
                (tower.get_id(), tower.get_reservations(), len(tower.get_occupants()))
                for tower in simulation.get_towers()
            ],
            [
                (helicopter.get_id(), helicopter.get_uses_remaining(),
                 helicopter.get_status(), helicopter.get_position().get_id())
                for helicopter in simulation.get_fleet().get_helicopters().all()
            ],
            len(simulation.get_fleet().get_flights().all()),
            simulation.get_clock().pending(),
            len(simulation.get_log()),
        )

    def assert_rejected_without_changes(self, helicopter_id, origin, destination, soldier_ids):
        before = self.snapshot()
        with self.assertRaises(FlightRejectedError):
            self.simulation.order_flight(helicopter_id, origin, destination, soldier_ids)
        self.assertEqual(self.snapshot(), before)

    def test_rejects_more_than_four_soldiers_without_changes(self):
        self.assert_rejected_without_changes(
            "helicopter-01", "B", "T1",
            [soldier.get_id() for soldier in self.soldiers],
        )

    def test_rejects_unknown_positions_soldiers_and_non_tower_destinations(self):
        self.assert_rejected_without_changes(
            "helicopter-01", "missing", "T1", ["infantry-01"],
        )
        self.assert_rejected_without_changes(
            "helicopter-01", "B", "P1", ["infantry-01"],
        )
        self.assert_rejected_without_changes(
            "helicopter-01", "B", "T1", ["missing-soldier"],
        )
        self.assert_rejected_without_changes(
            "helicopter-01", "B", "T1", ["infantry-01", "infantry-01"],
        )
        self.assert_rejected_without_changes(
            "helicopter-01", "P1", "T1", ["infantry-01"],
        )

    def test_rejects_a_busy_or_exhausted_helicopter_without_changes(self):
        self.simulation.order_flight(
            "helicopter-01", "B", "T1", ["infantry-01"],
        )
        self.assert_rejected_without_changes(
            "helicopter-01", "B", "T1", ["infantry-02"],
        )

        one_use_simulation = build_simulation(helicopter_max_uses=1)
        soldier = recruit_infantry(one_use_simulation, 1)[0]
        one_use_simulation.order_flight(
            "helicopter-01", "B", "T1", [soldier.get_id()],
        )
        one_use_simulation.start()
        one_use_simulation.advance(10)  # the whole operation takes about 4 s
        self.assertEqual(
            one_use_simulation.get_fleet().get_helicopters().all()[0].get_uses_remaining(), 0
        )
        before = (
            one_use_simulation.get_budget().get_available(),
            one_use_simulation.get_budget().get_reserved(),
            len(one_use_simulation.get_fleet().get_flights().all()),
        )
        with self.assertRaises(FlightRejectedError):
            one_use_simulation.order_flight(
                "helicopter-01", "B", "T1", [soldier.get_id()],
            )
        self.assertEqual(before, (
            one_use_simulation.get_budget().get_available(),
            one_use_simulation.get_budget().get_reserved(),
            len(one_use_simulation.get_fleet().get_flights().all()),
        ))

    def test_rejects_a_flight_after_the_confrontation_ended(self):
        simulation = build_simulation()
        soldier = recruit_infantry(simulation, 1)[0]
        simulation.start()
        simulation.advance(60)  # the undefended convoy reaches the exit at 22.5 s
        with self.assertRaises(SimulationStateError):
            simulation.order_flight("helicopter-01", "B", "T1", [soldier.get_id()])

    def test_rejects_insufficient_budget_without_changing_soldiers_or_capacity(self):
        simulation = build_simulation(helicopter_cost=2000)
        soldier = recruit_infantry(simulation, 1)[0]
        before = (
            simulation.get_budget().get_available(),
            simulation.get_budget().get_reserved(),
            soldier.get_status(),
            simulation.find_tower("T1").get_reservations(),
            len(simulation.get_fleet().get_flights().all()),
        )

        with self.assertRaises(FlightRejectedError):
            simulation.order_flight("helicopter-01", "B", "T1", [soldier.get_id()])

        self.assertEqual(before, (
            simulation.get_budget().get_available(),
            simulation.get_budget().get_reserved(),
            soldier.get_status(),
            simulation.find_tower("T1").get_reservations(),
            len(simulation.get_fleet().get_flights().all()),
        ))


class FlightOperationTests(unittest.TestCase):
    def test_travels_at_constant_speed_distributes_and_uses_one_helicopter_use(self):
        simulation = build_simulation(
            "ejemplo-minimo.json",
            helicopter_speed=2,
            helicopter_count=1,
            helicopter_max_uses=2,
        )
        soldiers = recruit_infantry(simulation, 4)
        flight = simulation.order_flight(
            "helicopter-01",
            "B",
            "T1",
            [soldier.get_id() for soldier in soldiers],
        )
        helicopter = simulation.get_fleet().get_helicopters().all()[0]
        self.assertEqual(helicopter.get_uses_remaining(), 1)
        self.assertEqual(helicopter.get_status().value, "in_flight")
        self.assertEqual(simulation.get_budget().get_reserved(), 100)
        self.assertEqual(simulation.get_budget().get_available(), 500)
        self.assertEqual(simulation.find_tower("T1").get_reservations(), [
            "infantry-01", "infantry-02", "infantry-03",
        ])

        simulation.start()
        first_leg_time = 2 ** 0.5 / 2
        simulation.advance(first_leg_time - 0.01)
        self.assertEqual(len(simulation.get_fleet().get_flights().find(flight.get_id()).get_onboard_soldiers()), 4)
        entries = simulation.advance(0.02)
        self.assertIn(LogKind.FLIGHT_DISTRIBUTION, kinds_of(entries))
        self.assertEqual(
            [soldier.get_id() for soldier in simulation.find_tower("T1").get_occupants()],
            ["infantry-01", "infantry-02", "infantry-03"],
        )
        self.assertEqual(helicopter.get_position().get_id(), "T1")

        simulation.advance(1)
        self.assertEqual(flight.get_status(), FlightStatus.COMPLETED)
        self.assertEqual(helicopter.get_position().get_id(), "B")
        self.assertEqual(helicopter.get_status().value, "available")
        self.assertEqual(helicopter.get_uses_remaining(), 1)
        self.assertEqual(simulation.get_budget().get_reserved(), 0)
        self.assertEqual(simulation.get_budget().get_available(), 500)
        self.assertEqual(soldiers[3].get_location_id(), "B")
        self.assertEqual(simulation.get_fleet().get_flights().all(), [])

    def test_reserves_entire_distribution_to_prevent_simultaneous_overbooking(self):
        simulation = build_simulation(helicopter_count=2)
        soldiers = recruit_infantry(simulation, 8)
        first = simulation.order_flight(
            "helicopter-01", "B", "T1",
            [soldier.get_id() for soldier in soldiers[:4]],
        )
        second = simulation.order_flight(
            "helicopter-02", "B", "T1",
            [soldier.get_id() for soldier in soldiers[4:]],
        )

        reservations = {
            tower.get_id(): len(tower.get_reservations())
            for tower in simulation.get_towers()
        }
        self.assertTrue(all(count <= 3 for count in reservations.values()))
        self.assertEqual(reservations["T1"], 3)
        self.assertEqual(reservations["T2"], 3)
        self.assertEqual(reservations["T3"], 2)
        self.assertEqual(first.get_planned_tower_ids(), ["T1", "T2"])
        self.assertEqual(second.get_planned_tower_ids(), ["T2", "T3"])

    def test_departing_tower_capacity_can_be_reserved_for_the_same_flight(self):
        simulation = build_simulation(helicopter_count=1, helicopter_speed=100)
        soldiers = recruit_infantry(simulation, 5)
        tower_t1 = simulation.find_tower("T1")
        tower_t2 = simulation.find_tower("T2")
        for soldier in soldiers[:3]:
            soldier.depart()
            tower_t1.arrive(soldier, 0)
        for soldier in soldiers[3:]:
            soldier.depart()
            tower_t2.arrive(soldier, 0)

        flight = simulation.order_flight(
            "helicopter-01",
            "T1",
            "T2",
            [soldier.get_id() for soldier in soldiers[:3]],
        )

        self.assertEqual(flight.get_planned_tower_ids(), ["T2", "T1"])
        self.assertEqual(tower_t1.get_reservations(), ["infantry-02", "infantry-03"])
        self.assertEqual(tower_t1.free_capacity(), 0)
        simulation.start()
        simulation.advance(0.22)
        self.assertEqual([s.get_id() for s in tower_t1.get_occupants()], [])
        self.assertEqual(tower_t1.get_reservations(), ["infantry-02", "infantry-03"])
        self.assertEqual(tower_t1.free_capacity(), 1)
        simulation.advance(1)
        self.assertEqual(
            [s.get_id() for s in tower_t1.get_occupants()],
            ["infantry-02", "infantry-03"],
        )
        self.assertEqual(tower_t1.get_reservations(), [])
        self.assertEqual(simulation.get_budget().get_reserved(), 0)

    def test_end_before_pickup_restores_reserved_soldiers_and_releases_conditional_places(self):
        simulation = build_simulation(
            helicopter_speed=0.01,
            time_limit=0.05,
        )
        soldiers = recruit_infantry(simulation, 5)
        tower_t1 = simulation.find_tower("T1")
        tower_t2 = simulation.find_tower("T2")
        for soldier in soldiers[:3]:
            soldier.depart()
            tower_t1.arrive(soldier, 0)
        for soldier in soldiers[3:]:
            soldier.depart()
            tower_t2.arrive(soldier, 0)

        flight = simulation.order_flight(
            "helicopter-01",
            "T1",
            "T2",
            [soldier.get_id() for soldier in soldiers[:3]],
        )
        self.assertEqual(tower_t1.get_reservations(), ["infantry-02", "infantry-03"])
        simulation.start()
        simulation.advance(0.1)

        self.assertEqual(flight.get_status(), FlightStatus.CANCELLED)
        self.assertEqual([s.get_id() for s in tower_t1.get_occupants()], [
            "infantry-01", "infantry-02", "infantry-03",
        ])
        self.assertEqual(tower_t1.get_reservations(), [])
        self.assertTrue(all(soldier.is_available() for soldier in soldiers[:3]))
        self.assertEqual(tower_t2.get_reservations(), [])
        self.assertEqual(simulation.get_budget().get_reserved(), 0)
        self.assertEqual(simulation.get_budget().get_available(), 900)

    def test_surplus_tower_ties_are_resolved_by_identifier(self):
        simulation = build_simulation(helicopter_count=1)
        tower_t2 = simulation.find_tower("T2")
        tower_t3 = simulation.find_tower("T3")
        tower_t3.get_vertex().set_coordinates(*tower_t2.get_position())
        soldiers = recruit_infantry(simulation, 4)

        flight = simulation.order_flight(
            "helicopter-01", "B", "T1",
            [soldier.get_id() for soldier in soldiers],
        )

        self.assertEqual(flight.get_planned_tower_ids(), ["T1", "T2"])

    def test_api_state_exposes_aircraft_flights_and_reserved_passengers(self):
        simulation = build_simulation("ejemplo-minimo.json", helicopter_count=1)
        soldiers = recruit_infantry(simulation, 1)
        simulation.order_flight(
            "helicopter-01", "B", "T1", [soldiers[0].get_id()],
        )

        state = SimulationStateResponse.from_entity(simulation)

        self.assertEqual(len(state.helicopters), 1)
        self.assertEqual(state.helicopters[0].status, "in_flight")
        self.assertEqual(state.helicopters[0].flight_id, "flight-01")
        self.assertEqual(len(state.flights), 1)
        self.assertEqual(state.flights[0].status, "approaching")
        self.assertEqual(state.soldiers[0].flight_id, "flight-01")

    def test_empty_approach_is_timed_and_cancelled_before_pickup_keeps_soldiers_at_origin(self):
        simulation = build_simulation(helicopter_speed=0.01)
        soldier = recruit_infantry(simulation, 1)[0]
        simulation.order_transport("B", "T1", TravelMode.FOOT, [soldier.get_id()])  # e19, 12 s
        simulation.start()
        simulation.advance(12)
        self.assertEqual(soldier.get_location_id(), "T1")

        flight = simulation.order_flight(
            "helicopter-01", "T1", "T2", [soldier.get_id()],
        )
        # Empty approach B (8, 6) -> T1 (14, 26).
        self.assertAlmostEqual(flight.get_arrival_time(), 12 + math.sqrt(436) / 0.01)
        self.assertFalse(soldier.is_available())
        simulation.advance(60)

        self.assertEqual(flight.get_status(), FlightStatus.CANCELLED)
        self.assertEqual(soldier.get_location_id(), "T1")
        self.assertEqual(soldier.get_status().value, "in_tower")
        self.assertTrue(soldier.is_available())
        self.assertEqual(simulation.get_budget().get_reserved(), 0)
        self.assertEqual(simulation.get_budget().get_available(), 1300)

    def test_unassigned_soldiers_return_to_base_and_active_flight_is_cancelled_at_match_end(self):
        simulation = build_simulation(
            "ejemplo-minimo.json",
            helicopter_count=1,
            helicopter_speed=0.01,
            helicopter_cost=100,
            initial_budget=1000,
        )
        soldiers = recruit_infantry(simulation, 4)
        flight = simulation.order_flight(
            "helicopter-01", "B", "T1",
            [soldier.get_id() for soldier in soldiers],
        )
        simulation.start()
        simulation.advance(0.1)
        simulation.advance(60)

        self.assertEqual(simulation.get_status().value, "defeat")
        self.assertEqual(flight.get_status(), FlightStatus.CANCELLED)
        self.assertEqual(simulation.get_budget().get_available(), 500)
        self.assertEqual(simulation.get_budget().get_reserved(), 0)
        self.assertEqual(simulation.find_tower("T1").get_reservations(), [])
        self.assertEqual(
            [soldier.get_status().value for soldier in soldiers],
            ["at_base", "at_base", "at_base", "at_base"],
        )
        self.assertEqual(
            simulation.get_fleet().get_helicopters().all()[0].get_position().get_id(), "B"
        )
        self.assertIn(LogKind.FLIGHT_CANCELLED, kinds_of(simulation.get_log()))


if __name__ == "__main__":
    unittest.main()
