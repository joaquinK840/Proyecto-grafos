from pydantic import BaseModel


class WaveCompositionResponse(BaseModel):
    """API representation of how many machines a wave brings.

    Attributes:
        robot / truck / tank: amount of each type.
    """

    robot: int
    truck: int
    tank: int

    @classmethod
    def from_entity(cls, composition: dict) -> "WaveCompositionResponse":
        """Build the response from ``wave_composition``.

        Receives:
            composition: {EnemyType: amount}.
        Returns:
            WaveCompositionResponse: the three amounts.
        """
        return cls(**{enemy_type.value: amount for enemy_type, amount in composition.items()})