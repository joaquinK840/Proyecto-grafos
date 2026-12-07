if __package__.startswith("backend."):
    from ..vertice.GE.vertexGE import VertexGE
    from .tower_errors import SoldierNotInTowerError, TowerCapacityError
    from .funciones.admit_soldier import admit_soldier
    from .departure_reservations import DepartureReservations
else:
    from core.vertice.GE.vertexGE import VertexGE
    from core.torre.tower_errors import SoldierNotInTowerError, TowerCapacityError
    from core.torre.funciones.admit_soldier import admit_soldier
    from core.torre.departure_reservations import DepartureReservations


class Tower:
    """A built tower during the confrontation (live state).

    It is created from the tower plan when the confrontation starts and
    never moves ("las torres no se reubicarán"). It keeps who is inside and
    the confirmed reservations of soldiers on their way. The planning result
    (``TowerPlan``) stays immutable; this class only holds the occupation.

    Capacity rule (points 5, 7 and 9): occupants + reservations <= 3. A
    flight may also hold a conditional reservation (``DepartureReservations``)
    for a place that a departing passenger will free; it only counts once
    that operation is active, so ``free_capacity`` is the single source of
    the free places.
    """

    MAX_SOLDIERS = 3

    def __init__(self, vertex: VertexGE):
        """Create an empty tower on a GE position.

        Receives:
            vertex: VertexGE where it is built; must be a tower candidate
                (it carries the surveillance radius and the height z).
        Returns:
            None.
        Raises:
            TypeError: if it is not a VertexGE.
            ValueError: if the position is not a tower candidate.
        """
        if not isinstance(vertex, VertexGE):
            raise TypeError("vertex must be a VertexGE")
        if not vertex.is_tower_candidate():
            raise ValueError(f"position {vertex.get_id()} is not a tower candidate")
        self._vertex = vertex
        self._occupants = []
        self._reservations = []
        self._departures = DepartureReservations()

    def get_id(self) -> str:
        """Return the tower identifier (the id of its position).

        Receives: nothing.
        Returns:
            str: GE vertex id.
        """
        return self._vertex.get_id()

    def get_vertex(self) -> VertexGE:
        """Return the GE position of the tower.

        Receives: nothing.
        Returns:
            VertexGE: the position.
        """
        return self._vertex

    def get_position(self) -> tuple:
        """Return the tower coordinates.

        Receives: nothing.
        Returns:
            tuple[float, float]: (x, y) of its position.
        """
        return self._vertex.get_coordinates()

    def get_height(self) -> float:
        """Return the tower height z (stored in the position, not duplicated).

        Receives: nothing.
        Returns:
            float: z >= 0.
        """
        return self._vertex.get_height()

    def get_occupants(self) -> list:
        """Return the soldiers inside the tower.

        Receives: nothing.
        Returns:
            list[Soldier]: copy, in arrival order.
        """
        return list(self._occupants)

    def get_reservations(self) -> list:
        """Return the reserved soldier ids.

        Receives: nothing.
        Returns:
            list[str]: copy, in reservation order.
        """
        return list(self._reservations)

    def free_capacity(self) -> int:
        """Return how many more soldiers can be assigned.

        Receives: nothing.
        Returns:
            int: 3 - occupants - reservations, where a conditional
            reservation (``DepartureReservations``) only counts once its
            group has left. It is the single source of the capacity rule.
        """
        return (self.MAX_SOLDIERS - len(self._occupants) - len(self._reservations)
                + self._departures.pending_count())

    def future_free_capacity(self, departing_soldiers: int = 0) -> int:
        """Return the free places once a known group leaves this tower.

        Receives:
            departing_soldiers: occupants that an operation will collect.
        Returns:
            int: free places after they leave, counting every conditional
            reservation (they will all be active by then).
        """
        return self.free_capacity() + departing_soldiers - self._departures.pending_count()

    def reserve(self, soldier_id: str) -> None:
        """Confirm a place for a soldier that is on its way.

        Receives:
            soldier_id: soldier that will arrive.
        Returns:
            None.
        Raises:
            ValueError: if it already has a reservation or is inside.
            TowerCapacityError: if there is no free place.
        """
        if soldier_id in self._reservations or self._has_occupant(soldier_id):
            raise ValueError(f"soldier {soldier_id} already has a place in tower {self.get_id()}")
        if self.free_capacity() <= 0:
            raise TowerCapacityError(f"tower {self.get_id()} is full")
        self._reservations.append(soldier_id)

    def reserve_after_departure(self, soldier_id: str, operation_id: str,
                                departing_soldier_ids: set) -> None:
        """Reserve a place that opens when an operation collects a group here.

        Receives:
            soldier_id: soldier the place is for (it may be leaving now).
            operation_id: operation (flight) that collects the group.
            departing_soldier_ids: occupants that operation collects.
        Returns:
            None.
        Raises:
            ValueError: if the soldier already has a place or stays inside.
            TowerCapacityError: if there is no place once the group leaves.
        """
        if soldier_id in self._reservations:
            raise ValueError(f"soldier {soldier_id} already has a place in tower {self.get_id()}")
        if self._has_occupant(soldier_id) and soldier_id not in departing_soldier_ids:
            raise ValueError(f"soldier {soldier_id} is not leaving tower {self.get_id()}")
        if self.future_free_capacity(len(departing_soldier_ids)) <= 0:
            raise TowerCapacityError(f"tower {self.get_id()} has no future free place")
        self._reservations.append(soldier_id)
        self._departures.add(soldier_id, operation_id)

    def activate_departure_reservations(self, operation_id: str) -> None:
        """Make the conditional places of an operation count (its group left).

        Receives:
            operation_id: operation that collected its group.
        Returns:
            None.
        """
        self._departures.activate(operation_id)

    def cancel_reservation(self, soldier_id: str) -> None:
        """Release a reserved place.

        Receives:
            soldier_id: soldier whose reservation is cancelled.
        Returns:
            None.
        Raises:
            SoldierNotInTowerError: if it had no reservation.
        """
        if soldier_id not in self._reservations:
            raise SoldierNotInTowerError(f"soldier {soldier_id} has no reservation in tower {self.get_id()}")
        self._reservations.remove(soldier_id)
        self._departures.release(soldier_id)

    def arrive(self, soldier, time: float) -> None:
        """Station an arriving soldier.

        Receives:
            soldier: Soldier that arrives.
            time: arrival time.
        Returns:
            None.
        How it works:
            Delegates to ``funciones.admit_soldier`` (uses its reservation
            or a free place, and stations the soldier).
        Raises:
            ValueError / TowerCapacityError: see ``admit_soldier``.
        """
        admit_soldier(self.get_id(), self._occupants, self._reservations,
                      self.free_capacity(), soldier, time)
        self._departures.release(soldier.get_id())

    def leave(self, soldier_id: str):
        """Take a soldier out of the tower.

        Receives:
            soldier_id: soldier that leaves.
        Returns:
            Soldier: the soldier, now IN_TRANSIT.
        Raises:
            SoldierNotInTowerError: if it is not inside.
        """
        soldier = next((unit for unit in self._occupants if unit.get_id() == soldier_id), None)
        if soldier is not None:
            self._occupants.remove(soldier)
            soldier.leave_tower()
            return soldier
        raise SoldierNotInTowerError(f"soldier {soldier_id} is not in tower {self.get_id()}")

    def _has_occupant(self, soldier_id: str) -> bool:
        """Tell whether a soldier is inside.

        Receives:
            soldier_id: soldier to look for.
        Returns:
            bool: True if it is one of the occupants.
        """
        return any(soldier.get_id() == soldier_id for soldier in self._occupants)
