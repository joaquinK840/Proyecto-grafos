from typing import Optional

if __package__.startswith("backend."):
    from .....utils.number_validator import validate_non_negative, validate_positive
else:
    from utils.number_validator import validate_non_negative, validate_positive


def validate_tower_data(is_tower_candidate: bool, surveillance_radius,
                        height) -> tuple[Optional[float], Optional[float]]:
    """Validate the tower data of a GE position according to its type.

    Receives:
        is_tower_candidate: True when the position type is TOWER_CANDIDATE.
        surveillance_radius: candidate R_V.
        height: candidate tower height z.
    Returns:
        tuple[Optional[float], Optional[float]]: (radius, height); both None
        when the position is not a tower candidate.
    How it works:
        - Tower candidate: the radius is required and > 0; the height is
          optional, defaults to 0 and must be >= 0.
        - Any other type: both must be None, so a position can never carry
          tower data that contradicts its type.
    Raises:
        TypeError / ValueError: if the values break the rules.
    """
    if not is_tower_candidate:
        if surveillance_radius is not None or height is not None:
            raise ValueError("only tower candidates can have surveillance_radius or height")
        return None, None

    if surveillance_radius is None:
        raise ValueError("a tower candidate requires surveillance_radius")
    radius = validate_positive(surveillance_radius, "surveillance_radius")
    tower_height = 0.0 if height is None else validate_non_negative(height, "height")
    return radius, tower_height
