from typing import Optional

if __package__.startswith("backend."):
    from .....utils.number_validator import validate_positive_int
else:
    from utils.number_validator import validate_positive_int


def validate_bridge_resistance(is_bridge: bool, edge_id: str, max_resistance,
                               current_resistance) -> tuple[Optional[int], Optional[int]]:
    """Validate the resistance values of a GE edge according to its type.

    Receives:
        is_bridge: True when the connection type is BRIDGE.
        edge_id: identifier of the edge, used in the error messages.
        max_resistance: candidate maximum resistance.
        current_resistance: candidate current resistance.
    Returns:
        tuple[Optional[int], Optional[int]]: (max, current); both None for
        paths.
    How it works:
        - Path: both values must be None (paths never wear out).
        - Bridge: max is required and must be a positive int; current
          defaults to max, must be a positive int and cannot exceed max.
    Raises:
        TypeError / ValueError: if the values break the rules.
    """
    if not is_bridge:
        if max_resistance is not None or current_resistance is not None:
            raise ValueError(f"edge {edge_id} is a path and cannot have resistance")
        return None, None

    if max_resistance is None:
        raise ValueError(f"bridge {edge_id} requires max_resistance")
    maximum = validate_positive_int(max_resistance, "max_resistance")
    current = maximum if current_resistance is None else validate_positive_int(
        current_resistance, "current_resistance"
    )
    if current > maximum:
        raise ValueError(f"bridge {edge_id}: current_resistance cannot exceed max_resistance")
    return maximum, current
