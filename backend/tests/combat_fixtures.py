"""Shared helpers to build towers, soldiers and machines in the tests."""
from backend.core.convoy.enemy_type import EnemyType
from backend.core.convoy.enemy_unit import EnemyUnit
from backend.core.torre.tower import Tower
from backend.core.tropa.soldier import Soldier
from backend.core.tropa.soldier_type import SoldierType
from backend.core.vertice.GE.position_type import PositionType
from backend.core.vertice.GE.vertexGE import VertexGE


def make_tower(tower_id: str = "T", x: float = 10, y: float = 10, height: float = 0) -> Tower:
    """Create an empty tower on a new tower candidate position.

    Receives:
        tower_id: id of the position.
        x, y: coordinates (positive, GE rule).
        height: tower height z.
    Returns:
        Tower: empty tower.
    """
    vertex = VertexGE(tower_id, x, y, PositionType.TOWER_CANDIDATE,
                      surveillance_radius=5, height=height)
    return Tower(vertex)


def station(tower: Tower, soldier_id: str, soldier_type: SoldierType, time: float = 0) -> Soldier:
    """Create a soldier and make it arrive at a tower.

    Receives:
        tower: tower that receives it.
        soldier_id: id of the new soldier.
        soldier_type: its specialty.
        time: arrival time.
    Returns:
        Soldier: the stationed soldier.
    """
    soldier = Soldier(soldier_id, soldier_type, "B")
    tower.arrive(soldier, time)
    return soldier


def machines(*specs) -> list:
    """Create machines from (id, EnemyType) pairs.

    Receives:
        specs: pairs (unit_id, EnemyType).
    Returns:
        list[EnemyUnit]: machines with full resistance.
    """
    return [EnemyUnit(unit_id, enemy_type) for unit_id, enemy_type in specs]


ROBOT = EnemyType.ROBOT
TRUCK = EnemyType.TRUCK
TANK = EnemyType.TANK
