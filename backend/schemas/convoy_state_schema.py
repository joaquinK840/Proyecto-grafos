from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.convoy.convoy import Convoy
    from .enemy_unit_state_schema import EnemyUnitStateResponse
    from .wave_composition_schema import WaveCompositionResponse
else:
    from core.convoy.convoy import Convoy
    from schemas.enemy_unit_state_schema import EnemyUnitStateResponse
    from schemas.wave_composition_schema import WaveCompositionResponse


class ConvoyStateResponse(BaseModel):
    """API representation of the current enemy wave at a given time.

    Attributes:
        wave: number of the current wave (1, 2, ...).
        next_wave: machines the next wave will bring.
        status: at_vertex or in_corridor.
        x, y: shared position of the formation.
        current_vertex: last intersection reached.
        previous_vertex: intersection visited before it (None at the start).
        corridor_id: corridor being crossed (None at an intersection).
        arrival_time: when it reaches the end of the corridor.
        visited: intersections visited, in order.
        planned_route: route of the last navigation decision.
        alive_count: machines still operative.
        units: every machine with its resistance.
    """

    wave: int
    next_wave: WaveCompositionResponse
    status: str
    x: float
    y: float
    current_vertex: str
    previous_vertex: Optional[str]
    corridor_id: Optional[str]
    arrival_time: Optional[float]
    visited: list[str]
    planned_route: list[str]
    alive_count: int
    units: list[EnemyUnitStateResponse]

    @classmethod
    def from_entity(cls, convoy: Convoy, now: float, last_decision,
                    next_wave: dict) -> "ConvoyStateResponse":
        """Build the response from the core convoy.

        Receives:
            convoy: Convoy.
            now: current logical time (for the interpolated position).
            last_decision: last NavigationDecision, or None.
            next_wave: ``wave_composition`` of the next wave.
        Returns:
            ConvoyStateResponse: serializable representation.
        """
        x, y = convoy.position(now)
        previous = convoy.get_previous_vertex()
        corridor = convoy.get_corridor()
        return cls(
            wave=convoy.get_wave(),
            next_wave=WaveCompositionResponse.from_entity(next_wave),
            status=convoy.get_status().value,
            x=x,
            y=y,
            current_vertex=convoy.get_current_vertex().get_id(),
            previous_vertex=previous.get_id() if previous else None,
            corridor_id=corridor.get_id() if corridor else None,
            arrival_time=convoy.get_arrival_time(),
            visited=[vertex.get_id() for vertex in convoy.get_visited()],
            planned_route=list(last_decision.route) if last_decision else [],
            alive_count=len(convoy.get_alive_units()),
            units=[EnemyUnitStateResponse.from_entity(unit) for unit in convoy.get_units()],
        )
