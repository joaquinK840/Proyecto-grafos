if __package__.startswith("backend."):
    from .node import Node
else:
    from core.estructurasAux.linked_list.node import Node


class LinkedList:
    """Singly linked list with references to its first and last node.

    It is the project base for every first-in-first-out structure: queues of
    the BFS, routes consumed corridor by corridor, pending requests or
    events. Keeping both ``head`` and ``tail`` makes inserting at the end and
    removing from the front O(1), unlike a Python list, where removing the
    first element shifts every other element (O(n)).

    Complexity:
        append, prepend, pop_front, peek_front, peek_back, is_empty, size: O(1).
        iteration: O(n).
    """

    def __init__(self):
        """Create an empty list.

        Receives: nothing.
        Returns:
            None.
        """
        self._head = None
        self._tail = None
        self._size = 0

    def append(self, value) -> None:
        """Insert a value at the end of the list.

        Receives:
            value: data to insert.
        Returns:
            None.
        How it works:
            Links a new node after the current tail and moves the tail to it.
            When the list is empty the new node is both head and tail.
        """
        node = Node(value)
        if self._tail is None:
            self._head = node
        else:
            self._tail.next = node
        self._tail = node
        self._size += 1

    def prepend(self, value) -> None:
        """Insert a value at the beginning of the list.

        Receives:
            value: data to insert.
        Returns:
            None.
        How it works:
            The new node points to the current head and becomes the head.
            When the list is empty it is also the tail.
        """
        self._head = Node(value, self._head)
        if self._tail is None:
            self._tail = self._head
        self._size += 1

    def pop_front(self):
        """Remove and return the first value.

        Receives: nothing.
        Returns:
            The value of the first node.
        How it works:
            Moves the head to the next node; if the list becomes empty the
            tail is cleared too, so both references stay consistent.
        Raises:
            IndexError: if the list is empty.
        """
        if self._head is None:
            raise IndexError("cannot pop from an empty linked list")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek_front(self):
        """Return the first value without removing it.

        Receives: nothing.
        Returns:
            The value of the first node.
        Raises:
            IndexError: if the list is empty.
        """
        if self._head is None:
            raise IndexError("cannot peek an empty linked list")
        return self._head.value

    def peek_back(self):
        """Return the last value without removing it.

        Receives: nothing.
        Returns:
            The value of the last node.
        Raises:
            IndexError: if the list is empty.
        """
        if self._tail is None:
            raise IndexError("cannot peek an empty linked list")
        return self._tail.value

    def is_empty(self) -> bool:
        """Tell whether the list has no nodes.

        Receives: nothing.
        Returns:
            bool: True if the list is empty.
        """
        return self._size == 0

    def size(self) -> int:
        """Return the number of nodes.

        Receives: nothing.
        Returns:
            int: amount of values stored (kept in a counter, O(1)).
        """
        return self._size

    def __len__(self) -> int:
        """Support ``len(linked_list)``.

        Receives: nothing.
        Returns:
            int: same as ``size()``.
        """
        return self._size

    def __iter__(self):
        """Iterate the values from the first to the last.

        Receives: nothing.
        Returns:
            Iterator over the stored values, without removing them.
        """
        node = self._head
        while node is not None:
            yield node.value
            node = node.next
