class stack:
    """LIFO stack (last in, first out) used by the depth-first traversal.

    Stores the items in a Python list whose end is the top of the stack.

    Complexity: push, pop, peek, is_empty and size are O(1).
    """

    def __init__(self):
        """Create an empty stack.

        Receives: nothing.
        Returns:
            None.
        """
        self.items = []

    def push(self, item):
        """Put an item on top of the stack.

        Receives:
            item: any value.
        Returns:
            None.
        """
        self.items.append(item)

    def pop(self):
        """Remove and return the item on top of the stack.

        Receives: nothing.
        Returns:
            The most recently pushed item.
        Raises:
            IndexError: if the stack is empty.
        """
        if self.is_empty():
            raise IndexError("no se puede retirar un elemento de una pila vacia")
        return self.items.pop()

    def peek(self):
        """Return the item on top without removing it.

        Receives: nothing.
        Returns:
            The most recently pushed item.
        Raises:
            IndexError: if the stack is empty.
        """
        if self.is_empty():
            raise IndexError("no se puede consultar una pila vacia")
        return self.items[-1]

    def is_empty(self):
        """Tell whether the stack has no items.

        Receives: nothing.
        Returns:
            bool: True if the stack is empty.
        """
        return len(self.items) == 0

    def size(self):
        """Return the number of items in the stack.

        Receives: nothing.
        Returns:
            int: amount of items.
        """
        return len(self.items)
