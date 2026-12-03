from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.presupuesto.budget import Budget
else:
    from core.presupuesto.budget import Budget


class BudgetStateResponse(BaseModel):
    """API representation of the budget (point 10).

    Attributes:
        available: money that can be spent now.
        reserved: money promised to pending operations.
    """

    available: int
    reserved: int

    @classmethod
    def from_entity(cls, budget: Budget) -> "BudgetStateResponse":
        """Build the response from the core budget.

        Receives:
            budget: Budget of the confrontation.
        Returns:
            BudgetStateResponse: serializable representation.
        """
        return cls(available=budget.get_available(), reserved=budget.get_reserved())
