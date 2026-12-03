import json
import pathlib
import unittest

from backend.core.torre.funciones.build_towers import build_towers
from backend.core.torre.tower import Tower
from backend.core.torre.tower_errors import SoldierNotInTowerError, TowerCapacityError
from backend.core.tropa.soldier import Soldier
from backend.core.tropa.soldier_status import SoldierStatus
from backend.core.tropa.soldier_type import SoldierType
from backend.core.vertice.GE.position_type import PositionType
from backend.core.vertice.GE.vertexGE import VertexGE
from backend.core.vertice.GM.vertexGM import VertexGM
from backend.repository.scenario_repository import ScenarioRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.service.elevated_graph.elevated_graph import ElevatedGraphService
from backend.service.scenario.scenario import ScenarioService
from backend.tests.combat_fixtures import make_tower

SCENARIOS_DIR = pathlib.Path(__file__).resolve().parents[2] / "scenarios"


def infantry(soldier_id: str) -> Soldier:
    """Create an infantry soldier at the base."""
    return Soldier(soldier_id, SoldierType.INFANTRY, "B")


class TowerCapacityTests(unittest.TestCase):
    """Capacity 3 counting occupants AND confirmed reservations."""

    def setUp(self):
        self.tower = make_tower(height=2)

    def test_only_tower_candidates(self):
        with self.assertRaises(ValueError):
            Tower(VertexGE("H", 1, 1, PositionType.HELIPORT))
        with self.assertRaises(TypeError):
            Tower(VertexGM("M", 0, 0))

    def test_height_comes_from_the_position(self):
        self.assertEqual(self.tower.get_height(), 2)

    def test_reservations_count_for_capacity(self):
        self.tower.reserve("a")
        self.tower.reserve("b")
        self.tower.arrive(infantry("c"), 0)
        self.assertEqual(self.tower.free_capacity(), 0)
        with self.assertRaises(TowerCapacityError):
            self.tower.reserve("d")
        intruder = infantry("d")
        with self.assertRaises(TowerCapacityError):
            self.tower.arrive(intruder, 1)
        self.assertEqual(intruder.get_status(), SoldierStatus.AT_BASE)  # nothing changed

    def test_reserved_soldier_uses_its_place(self):
        for soldier_id in ("a", "b", "c"):
            self.tower.reserve(soldier_id)
        self.tower.arrive(infantry("a"), 5)
        self.assertEqual([s.get_id() for s in self.tower.get_occupants()], ["a"])
        self.assertEqual(self.tower.get_reservations(), ["b", "c"])
        self.assertEqual(self.tower.free_capacity(), 0)

    def test_cancel_and_duplicate_reservations(self):
        self.tower.reserve("a")
        with self.assertRaises(ValueError):
            self.tower.reserve("a")
        self.tower.cancel_reservation("a")
        self.assertEqual(self.tower.free_capacity(), 3)
        with self.assertRaises(SoldierNotInTowerError):
            self.tower.cancel_reservation("a")

    def test_leave(self):
        soldier = infantry("a")
        self.tower.arrive(soldier, 0)
        self.assertIs(self.tower.leave("a"), soldier)
        self.assertEqual(soldier.get_status(), SoldierStatus.IN_TRANSIT)
        self.assertEqual(self.tower.free_capacity(), 3)
        with self.assertRaises(SoldierNotInTowerError):
            self.tower.leave("a")


class BuildTowersTests(unittest.TestCase):
    """Towers come from the plan and keep its order."""

    def test_towers_follow_the_plan(self):
        repository = ScenarioRepository()
        data = json.loads((SCENARIOS_DIR / "ejemplo-completo.json").read_text(encoding="utf-8"))
        ScenarioService(repository).load(ScenarioPayload.model_validate(data))
        plan = ElevatedGraphService(repository).plan_towers()

        towers = build_towers(plan)

        self.assertEqual([t.get_id() for t in towers], [s.vertex.get_id() for s in plan.get_towers()])
        self.assertTrue(all(t.free_capacity() == 3 for t in towers))


if __name__ == "__main__":
    unittest.main()
