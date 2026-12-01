import unittest

from backend.domain.logical_clock import LogicalClock


class LogicalClockTests(unittest.TestCase):
    def test_advances_only_when_explicitly_requested(self):
        clock = LogicalClock()
        self.assertEqual(clock.get_seconds(), 0)
        self.assertEqual(clock.advance(2.5), 2.5)
        self.assertEqual(clock.advance(1), 3.5)

    def test_rejects_negative_duration_without_changing_time(self):
        clock = LogicalClock()
        with self.assertRaises(ValueError):
            clock.advance(-1)
        self.assertEqual(clock.get_seconds(), 0)

    def test_rejects_non_finite_duration_without_changing_time(self):
        clock = LogicalClock()
        with self.assertRaises(ValueError):
            clock.advance(float("inf"))
        self.assertEqual(clock.get_seconds(), 0)

    def test_rejects_an_advance_that_would_overflow_the_clock(self):
        clock = LogicalClock()
        clock.advance(1e308)
        with self.assertRaises(ValueError):
            clock.advance(1e308)
        self.assertEqual(clock.get_seconds(), 1e308)


if __name__ == "__main__":
    unittest.main()
