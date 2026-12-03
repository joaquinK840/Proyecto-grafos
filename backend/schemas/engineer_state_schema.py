from typing import Optional

from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.ingeniero.engineer import Engineer
else:
    from core.ingeniero.engineer import Engineer


class EngineerStateResponse(BaseModel):
    """API representation of an engineer of the repair crews.

    Attributes:
        id: engineer id.
        status: at_base, in_transit or repairing.
        location_id: GE vertex where it stands (None while walking).
        job_id: repair it belongs to (None when waiting at the base).
    """

    id: str
    status: str
    location_id: Optional[str]
    job_id: Optional[str]

    @classmethod
    def from_entity(cls, engineer: Engineer, job_id: Optional[str]) -> "EngineerStateResponse":
        """Build the response from a core engineer.

        Receives:
            engineer: Engineer.
            job_id: id of its repair in progress, or None.
        Returns:
            EngineerStateResponse: serializable representation.
        """
        return cls(
            id=engineer.get_id(),
            status=engineer.get_status().value,
            location_id=engineer.get_location_id(),
            job_id=job_id,
        )
