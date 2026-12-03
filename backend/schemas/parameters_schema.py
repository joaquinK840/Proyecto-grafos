from pydantic import BaseModel, ConfigDict, Field


class ExecutionParametersInput(BaseModel):
    """Execution parameters of a scenario.

    The range constraints live here for now because no core entity owns
    these values yet; when towers, budget, etc. exist they should move to
    their own classes.

    Attributes:
        tower_limit: K, maximum number of towers (> 0).
        reference_time: D0, reference time for the tower score (> 0).
        danger_alpha: alpha, danger to time penalty coefficient (>= 0).
        height_beta: beta, tower height range factor (>= 0).
        bridge_rebuild_time: seconds of work to rebuild a bridge once the
            crew is there (>= 0).
        bridge_rebuild_people: N engineers each repair needs (> 0, 2 by
            default).
        engineer_cost: price of one engineer (>= 0, 100 by default).
        infantry_cost: price of one infantry soldier (>= 0, 100 by default).
        sniper_cost: price of one sniper soldier (>= 0, 300 by default).
        artillery_cost: price of one artillery soldier (>= 0, 500 by default).
        initial_budget: starting budget (>= 0).
        time_limit: seconds until victory by resistance (> 0).
        combat_interval: seconds between two combat updates of the logical
            clock (> 0, 0.1 by default).
        helicopter_count: maximum number of aircraft that can be purchased.
        helicopter_speed: flight speed in coordinate units per second.
        helicopter_purchase_cost: price paid once to buy an aircraft.
        helicopter_cost: fixed cost charged once per flight operation.
        helicopter_max_uses: operations allowed per aircraft.
    """

    model_config = ConfigDict(extra="forbid")

    tower_limit: int = Field(default=3, gt=0)
    reference_time: float = Field(default=1, gt=0)
    danger_alpha: float = Field(default=0, ge=0)
    height_beta: float = Field(default=0, ge=0)
    bridge_rebuild_time: float = Field(default=10, ge=0)
    bridge_rebuild_people: int = Field(default=2, gt=0)
    engineer_cost: int = Field(default=100, ge=0)
    infantry_cost: int = Field(default=100, ge=0)
    sniper_cost: int = Field(default=300, ge=0)
    artillery_cost: int = Field(default=500, ge=0)
    initial_budget: int = Field(default=0, ge=0)
    time_limit: float = Field(default=300, gt=0)
    combat_interval: float = Field(default=0.1, gt=0)
    helicopter_count: int = Field(default=1, gt=0)
    helicopter_speed: float = Field(default=10, gt=0)
    helicopter_purchase_cost: int = Field(default=100, ge=0)
    helicopter_cost: int = Field(default=100, ge=0)
    helicopter_max_uses: int = Field(default=3, gt=0)
