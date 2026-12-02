class Node:
    """Node of a singly linked list.

    Attributes:
        value: data stored in the node.
        next: following node, or None when it is the last one.
    """

    __slots__ = ("value", "next")

    def __init__(self, value, next_node: "Node | None" = None):
        """Create a node.

        Receives:
            value: data to store.
            next_node: node that follows it (None by default).
        Returns:
            None.
        How it works:
            ``__slots__`` avoids a per-node dictionary, which keeps long lists
            (routes, event queues) light in memory.
        """
        self.value = value
        self.next = next_node
