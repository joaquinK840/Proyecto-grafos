from pydantic import BaseModel, ConfigDict, Field


class BuildTowerRequest(BaseModel):
    """Body of ``POST /api/simulation/towers``.

    Attributes:
        vertex_id: GE tower candidate where the player builds the tower.
    """

    model_config = ConfigDict(extra="forbid")

    vertex_id: str = Field(min_length=1)