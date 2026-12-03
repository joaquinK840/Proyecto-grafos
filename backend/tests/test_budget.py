import unittest

from backend.core.presupuesto.budget import Budget
from backend.core.presupuesto.budget_errors import InsufficientBudgetError


class BudgetTests(unittest.TestCase):
    """Available and reserved money, never negative (point 10)."""

    def test_spend_and_earn(self):
        budget = Budget(1000)
        budget.spend(300)
        budget.earn(150)
        self.assertEqual((budget.get_available(), budget.get_reserved()), (850, 0))

    def test_spending_more_than_available_changes_nothing(self):
        budget = Budget(100)
        with self.assertRaises(InsufficientBudgetError):
            budget.spend(101)
        self.assertEqual(budget.get_available(), 100)
        budget.spend(100)  # exactly the balance is allowed
        self.assertEqual(budget.get_available(), 0)

    def test_reservations_are_kept_apart(self):
        budget = Budget(500)
        budget.reserve(200)
        self.assertEqual((budget.get_available(), budget.get_reserved()), (300, 200))
        budget.commit_reservation(50)   # charged
        budget.release_reservation(150)  # returned
        self.assertEqual((budget.get_available(), budget.get_reserved()), (450, 0))
        with self.assertRaises(InsufficientBudgetError):
            budget.reserve(451)
        with self.assertRaises(ValueError):
            budget.release_reservation(1)

    def test_amounts_must_be_non_negative_integers(self):
        with self.assertRaises(ValueError):
            Budget(-1)
        with self.assertRaises(TypeError):
            Budget(10.5)
        with self.assertRaises(TypeError):
            Budget(100).spend(True)
        with self.assertRaises(ValueError):
            Budget(100).earn(-5)


if __name__ == "__main__":
    unittest.main()
