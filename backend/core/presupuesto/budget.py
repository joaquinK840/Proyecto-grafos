if __package__.startswith("backend."):
    from .budget_errors import InsufficientBudgetError
    from ...utils.number_validator import validate_non_negative_int
else:
    from core.presupuesto.budget_errors import InsufficientBudgetError
    from utils.number_validator import validate_non_negative_int


class Budget:
    """Money of the resistance during a confrontation (point 10).

    It distinguishes two amounts, as the project statement requires:
        - available: money that can be spent right now;
        - reserved: money already promised to an operation that has not
          been charged yet (helicopter flights, point 9).
    Rules: no operation can leave any amount negative, and a rejected
    operation changes nothing. Purchases are paid with ``spend``; every
    destroyed machine adds its reward once with ``earn`` (also kept as the
    total earned); a flight reserves its cost when authorized and charges it
    when it ends. Ground transport is free, so it never touches the budget.
    """

    def __init__(self, initial: int):
        """Create the budget with the initial amount of the scenario JSON.

        Receives:
            initial: ``initial_budget`` (integer >= 0).
        Returns:
            None.
        Raises:
            TypeError / ValueError: if the amount is not a non-negative integer.
        """
        self._available = validate_non_negative_int(initial, "initial")
        self._reserved = 0
        self._earned = 0

    def get_available(self) -> int:
        """Return the money that can be spent now.

        Receives: nothing.
        Returns:
            int: available amount.
        """
        return self._available

    def get_reserved(self) -> int:
        """Return the money promised to pending operations.

        Receives: nothing.
        Returns:
            int: reserved amount.
        """
        return self._reserved

    def get_earned(self) -> int:
        """Return the rewards earned by destroying machines.

        Receives: nothing.
        Returns:
            int: total added with ``earn`` (each machine pays once).
        """
        return self._earned

    def describe_shortfall(self, amount: int) -> str:
        """Explain why an amount cannot be paid.

        Receives:
            amount: cost that is not affordable.
        Returns:
            str: the single "insufficient budget" message of the project,
            reused by every rejection that depends on money.
        """
        return f"insufficient budget: {amount} needed, {self._available} available"

    def can_afford(self, amount: int) -> bool:
        """Tell whether an amount can be paid from the available money.

        Receives:
            amount: cost to check (integer >= 0).
        Returns:
            bool: True if available >= amount.
        """
        return self._available >= validate_non_negative_int(amount, "amount")

    def spend(self, amount: int) -> None:
        """Pay an amount from the available money (soldier purchase).

        Receives:
            amount: cost (integer >= 0).
        Returns:
            None.
        How it works:
            Checks first and only then subtracts, so a rejected payment
            leaves the budget unchanged.
        Raises:
            InsufficientBudgetError: if the balance would become negative.
        """
        if not self.can_afford(amount):
            raise InsufficientBudgetError(self.describe_shortfall(amount))
        self._available -= amount

    def earn(self, amount: int) -> None:
        """Add the reward of destroyed machines to the available money.

        Receives:
            amount: reward (integer >= 0).
        Returns:
            None.
        How it works:
            The reward is also added to the total earned, so the rewards are
            counted in one place (point 10: each machine pays once).
        """
        validate_non_negative_int(amount, "amount")
        self._available += amount
        self._earned += amount

    def reserve(self, amount: int) -> None:
        """Move money from available to reserved.

        Receives:
            amount: amount to reserve (integer >= 0).
        Returns:
            None.
        Raises:
            InsufficientBudgetError: if there is not enough available money.
        """
        self.spend(amount)
        self._reserved += amount

    def commit_reservation(self, amount: int) -> None:
        """Charge money that was reserved (the operation happened).

        Receives:
            amount: reserved amount to charge (integer >= 0).
        Returns:
            None.
        Raises:
            ValueError: if more than the reserved amount is charged.
        """
        if validate_non_negative_int(amount, "amount") > self._reserved:
            raise ValueError(f"cannot charge {amount}: only {self._reserved} reserved")
        self._reserved -= amount

    def release_reservation(self, amount: int) -> None:
        """Return reserved money to the available amount (operation cancelled).

        Receives:
            amount: reserved amount to release (integer >= 0).
        Returns:
            None.
        Raises:
            ValueError: if more than the reserved amount is released.
        """
        self.commit_reservation(amount)
        self._available += amount
