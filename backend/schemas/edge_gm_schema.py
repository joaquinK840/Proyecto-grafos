from pydantic import BaseModel, ConfigDict


class EdgeGMInput(BaseModel):
    """Shape of a GM corridor inside the scenario JSON.

    ``v1`` / ``v2`` are vertex identifiers. Only checks types; positive
    length and speed are enforced by ``EdgeGM`` when the graph is built.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    v1: str
    v2: str
    length: float
    speed: float
