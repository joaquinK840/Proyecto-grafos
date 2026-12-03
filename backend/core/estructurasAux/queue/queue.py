if __package__.startswith("backend."):
    from ..linked_list.linked_list import LinkedList
else:
    from core.estructurasAux.linked_list.linked_list import LinkedList


class queue:
    """FIFO queue (first in, first out).

    Used today by the breadth-first traversal and, later, for routes consumed
    corridor by corridor, pending transport requests and temporal events.

    It is built on the project ``LinkedList``: items enter at the tail and
    leave from the head, so every operation is O(1). (A Python list would
    make ``dequeue`` O(n), because removing its first element shifts all the
    others, turning BFS into O(V^2 + E).)

    Complexity: enqueue, dequeue, peek, is_empty and size are O(1).
    """

    def __init__(self):
        """Create an empty queue.

        Receives: nothing.
        Returns:
            None.
        """
        self._items = LinkedList()

    def enqueue(self, item):
        """Add an item at the back of the queue.

        Receives:
            item: any value.
        Returns:
            None.
        How it works:
            Appends it to the tail of the linked list, O(1).
        """
        self._items.append(item)

    def dequeue(self):
        """Remove and return the item at the front of the queue.

        Receives: nothing.
        Returns:
            The oldest item still in the queue.
        How it works:
            Removes the head of the linked list, O(1).
        Raises:
            IndexError: if the queue is empty.
        """
        if self.is_empty():
            raise IndexError("no se puede retirar un elemento de una cola vacia")
        return self._items.pop_front()

    def peek(self):
        """Return the item at the front without removing it.

        Receives: nothing.
        Returns:
            The oldest item still in the queue.
        Raises:
            IndexError: if the queue is empty.
        """
        if self.is_empty():
            raise IndexError("no se puede consultar una cola vacia")
        return self._items.peek_front()

    def is_empty(self):
        """Tell whether the queue has no items.

        Receives: nothing.
        Returns:
            bool: True if the queue is empty.
        """
        return self._items.is_empty()

    def size(self):
        """Return the number of items in the queue.

        Receives: nothing.
        Returns:
            int: amount of items.
        """
        return self._items.size()

    def __iter__(self):
        """Iterate the items from front to back without removing them.

        Receives: nothing.
        Returns:
            Iterator over the items in FIFO order.
        How it works:
            Delegates to the linked list iteration, O(n) for the whole walk.
            Used to show what is still pending (for example, the remaining
            edges of a soldier transport).
        """
        return iter(self._items)
