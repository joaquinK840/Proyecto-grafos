from typing import Optional


class Registry:
    """Entities of one kind indexed by id, in insertion order.

    Soldiers, engineers, helicopters, ground trips, flights and repair jobs
    are all kept in a ``Registry``, so adding (with the duplicate check),
    finding, listing and removing are written once. Python keeps dict
    insertion order, so listing returns the creation order.

    Complexity: add, find and drop O(1); all O(n).
    """

    def __init__(self, kind: str):
        """Create an empty registry.

        Receives:
            kind: name of what it stores, used in error messages.
        Returns:
            None.
        """
        self._kind = kind
        self._items = {}

    def add(self, item) -> None:
        """Store a new entity.

        Receives:
            item: entity with ``get_id()``.
        Returns:
            None.
        Raises:
            ValueError: if an entity with the same id is already stored.
        """
        item_id = item.get_id()
        if item_id in self._items:
            raise ValueError(f"{self._kind} {item_id} already exists")
        self._items[item_id] = item

    def find(self, item_id: str) -> Optional[object]:
        """Return an entity by id.

        Receives:
            item_id: identifier to look for.
        Returns:
            Optional[object]: the entity, or None if it is not stored.
        """
        return self._items.get(item_id)

    def all(self) -> list:
        """Return every stored entity.

        Receives: nothing.
        Returns:
            list: copy, in insertion order.
        """
        return list(self._items.values())

    def drop(self, item_id: str) -> None:
        """Forget an entity (finished trip, closed flight...).

        Receives:
            item_id: identifier to remove; unknown ids are ignored.
        Returns:
            None.
        """
        self._items.pop(item_id, None)

    def __len__(self) -> int:
        """Return how many entities are stored.

        Receives: nothing.
        Returns:
            int: size.
        """
        return len(self._items)

    def __iter__(self):
        """Iterate the stored entities in insertion order.

        Receives: nothing.
        Returns:
            Iterator over the entities.
        """
        return iter(list(self._items.values()))
