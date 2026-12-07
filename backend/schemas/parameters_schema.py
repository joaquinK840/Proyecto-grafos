from pydantic import BaseModel, ConfigDict, Field


class ExecutionParametersInput(BaseModel):
    """Execution parameters of a scenario.

    This is the single place of the JSON defaults. The ranges are checked
    here as shape rules (so a bad file answers 422 before anything is
    built); the core settings classes keep their own invariants.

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
        tower_cost: price of one tower built by the player (>= 0, 200 by
            default); ``tower_limit`` K is the most towers a game can build.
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
        wave_initial_robots: robots of wave 1 (> 0, 5 by default).
        wave_robot_increment: robots added by every wave (>= 0, 5).
        wave_truck_every / wave_truck_count: every N waves add M trucks
            (N > 0, M >= 0; 2 and 2 by default).
        wave_tank_every / wave_tank_count: every N waves add M tanks
            (N > 0, M >= 0; 3 and 2 by default).
    """

    model_config = ConfigDict(extra="forbid")

    tower_limit: int = Field(default=3, gt=0)
    reference_time: float = Field(default=1, gt=0)
    danger_alpha: float = Field(default=0, ge=0)
    height_beta: float = Field(default=0, ge=0)
    bridge_rebuild_time: float = Field(default=10, ge=0)
    bridge_rebuild_people: int = Field(default=2, gt=0)
    engineer_cost: int = Field(default=100, ge=0)
    tower_cost: int = Field(default=200, ge=0)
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
    wave_initial_robots: int = Field(default=5, gt=0)
    wave_robot_increment: int = Field(default=5, ge=0)
    wave_truck_every: int = Field(default=2, gt=0)
    wave_truck_count: int = Field(default=2, ge=0)
    wave_tank_every: int = Field(default=3, gt=0)
    wave_tank_count: int = Field(default=2, ge=0)
