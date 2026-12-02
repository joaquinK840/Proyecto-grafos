from pydantic import BaseModel, ConfigDict, Field


class AdvanceRequest(BaseModel):
    """Body to advance the logical clock.

    Attributes:
        seconds: logical seconds to advance (0 < seconds <= 60). The interface
            chooses how many per frame, so the clock does not depend on the
            drawing frequency.
    """

    model_config = ConfigDict(extra="forbid")

    seconds: float = Field(gt=0, le=60)
