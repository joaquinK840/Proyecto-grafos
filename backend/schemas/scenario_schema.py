from pydantic import BaseModel, ConfigDict, Field

if __package__.startswith("backend."):
    from .graph_ge_schema import GraphGEInput
    from .graph_gm_schema import GraphGMInput
    from .parameters_schema import ExecutionParametersInput
else:
    from schemas.graph_ge_schema import GraphGEInput
    from schemas.graph_gm_schema import GraphGMInput
    from schemas.parameters_schema import ExecutionParametersInput


class ScenarioPayload(BaseModel):
    """Shape of the full scenario JSON.

    Reuses the GE / GM graph schemas and the parameters schema (the enemy
    waves are generated from ``parameters``; there is no fixed convoy). ``base_id``, ``entry_id`` and ``exit_id`` must match the
    vertices marked as base / entry / exit (checked by the scenario
    service).
    """

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    ge: GraphGEInput
    gm: GraphGMInput
    base_id: str
    entry_id: str
    exit_id: str
    parameters: ExecutionParametersInput = ExecutionParametersInput()
