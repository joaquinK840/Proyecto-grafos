from dataclasses import dataclass

if __package__.startswith("backend."):
    from ..helicoptero.helicopter import Helicopter
    from ..tropa.soldier import Soldier
    from ..torre.tower import Tower
    from ..vertice.GE.vertexGE import VertexGE
else:
    from core.helicoptero.helicopter import Helicopter
    from core.tropa.soldier import Soldier
    from core.torre.tower import Tower
    from core.vertice.GE.vertexGE import VertexGE


@dataclass(frozen=True)
class FlightPlan:
    """Validated request data and capacity reservations for one operation."""

    helicopter: Helicopter
    origin: VertexGE
    destination: VertexGE
    soldiers: tuple[Soldier, ...]
    tower_assignments: tuple[tuple[Tower, tuple[str, ...]], ...]
    unassigned_soldier_ids: tuple[str, ...]
