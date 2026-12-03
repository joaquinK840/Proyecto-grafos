from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class TransportRequest:
    """A ground transport request that passed every check (point 7).

    Produced by ``funciones.validate_transport_request``; holding one means
    the operation can be executed without failing halfway.

    Attributes:
        mode: TravelMode of the operation.
        origin: VertexGE where the soldiers are now.
        destination: VertexGE where they go.
        soldiers: Soldier list to move (1 on foot, 1 or 2 by motorcycle).
        tower: built Tower at the destination, or None if the destination
            is not a tower (then no capacity is needed).
        route: PathResult of the fastest route for that mode.
    """

    mode: object
    origin: object
    destination: object
    soldiers: list
    tower: Optional[object]
    route: object
