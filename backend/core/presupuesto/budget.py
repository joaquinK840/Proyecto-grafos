if __package__.startswith("backend."):
    from .budget_errors import InsufficientBudgetError
else:
    from core.presupuesto.budget_errors import InsufficientBudgetError


class Budget:
    """Money of the resistance during a confrontation (point 10).

    It distinguishes two amounts, as the project statement requires:
        - available: money that can be spent right now;
        - reserved: money already promised to an operation that has not
          been charged yet (helicopter flights, point 9).
    Rules: no operation can leave any amount negative, and a rejected
    operation changes nothing. Soldiers are paid with ``spend``; every
    destroyed machine adds its reward once with ``earn``. Ground transport
    is free, so it never touches the budget.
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
        self._available = self._validate_amount(initial, "initial")
        self._reserved = 0

    @staticmethod
    def _validate_amount(amount, field_name: str) -> int:
        """Validate a money amount.

        Receives:
            amount: candidate value.
            field_name: name used in the error message.
        Returns:
            int: the same amount once validated.
        How it works:
            Costs, rewards and the initial budget are whole numbers, so
            only integers >= 0 are accepted (``bool`` is rejected because it
            is a subclass of ``int``).
        Raises:
            TypeError: if it is not an integer.
            ValueError: if it is negative.
        """
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise TypeError(f"{field_name} must be an integer")
        if amount < 0:
            raise ValueError(f"{field_name} cannot be negative")
        return amount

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

    def can_afford(self, amount: int) -> bool:
        """Tell whether an amount can be paid from the available money.

        Receives:
            amount: cost to check (integer >= 0).
        Returns:
            bool: True if available >= amount.
        """
        return self._available >= self._validate_amount(amount, "amount")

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
            raise InsufficientBudgetError(
                f"insufficient budget: {amount} needed, {self._available} available"
            )
        self._available -= amount

    def earn(self, amount: int) -> None:
        """Add income to the available money (rewards of destroyed machines).

        Receives:
            amount: income (integer >= 0).
        Returns:
            None.
        """
        self._available += self._validate_amount(amount, "amount")

    # Added for future functions: helicopter flights (point 9) reserve their
    # cost when authorized and charge or release it later.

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
        if self._validate_amount(amount, "amount") > self._reserved:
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
