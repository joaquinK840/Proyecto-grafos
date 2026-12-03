class InsufficientBudgetError(ValueError):
    """Raised when an operation would leave the available budget negative (point 10)."""
