import time
import unittest

from backend.core.estructurasAux.linked_list.linked_list import LinkedList
from backend.core.estructurasAux.queue.queue import queue
from backend.core.estructurasAux.stack.stack import stack


class LinkedListTests(unittest.TestCase):
    """Tests for the project singly linked list."""

    def test_append_prepend_and_pop_front_keep_order(self):
        items = LinkedList()
        items.append(2)
        items.append(3)
        items.prepend(1)

        self.assertEqual(list(items), [1, 2, 3])
        self.assertEqual((items.peek_front(), items.peek_back(), len(items)), (1, 3, 3))
        self.assertEqual([items.pop_front() for _ in range(3)], [1, 2, 3])
        self.assertTrue(items.is_empty())

    def test_tail_is_reset_when_emptied(self):
        items = LinkedList()
        items.append("a")
        items.pop_front()
        items.append("b")  # must become head and tail again
        self.assertEqual((items.peek_front(), items.peek_back()), ("b", "b"))

    def test_empty_operations_raise(self):
        items = LinkedList()
        for operation in (items.pop_front, items.peek_front, items.peek_back):
            with self.assertRaises(IndexError):
                operation()


class QueueAndStackTests(unittest.TestCase):
    """FIFO / LIFO behaviour of the auxiliary structures."""

    def test_queue_is_fifo(self):
        pending = queue()
        for value in "abc":
            pending.enqueue(value)
        self.assertEqual(pending.peek(), "a")
        self.assertEqual([pending.dequeue() for _ in range(3)], ["a", "b", "c"])
        with self.assertRaises(IndexError):
            pending.dequeue()

    def test_stack_is_lifo(self):
        pending = stack()
        for value in "abc":
            pending.push(value)
        self.assertEqual([pending.pop() for _ in range(3)], ["c", "b", "a"])

    def test_dequeue_does_not_grow_with_queue_size(self):
        # O(1) dequeue: emptying 200 000 items must stay far below the
        # quadratic cost a list.pop(0) queue would have.
        pending = queue()
        for value in range(200_000):
            pending.enqueue(value)
        start = time.perf_counter()
        while not pending.is_empty():
            pending.dequeue()
        self.assertLess(time.perf_counter() - start, 2.0)


if __name__ == "__main__":
    unittest.main()
