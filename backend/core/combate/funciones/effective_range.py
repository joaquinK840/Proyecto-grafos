if __package__.startswith("backend."):
    from ....utils.number_validator import validate_non_negative, validate_positive
else:
    from utils.number_validator import validate_non_negative, validate_positive


def effective_range(base_range: float, height: float, beta: float) -> float:
    """Compute the effective range of a soldier in a tower (point 5).

    Receives:
        base_range: R_base of the soldier specialty (> 0).
        height: z, height of the tower (>= 0).
        beta: β of the scenario (>= 0), how much each unit of height adds.
    Returns:
        float: R_ef = R_base · (1 + β · z).
    How it works:
        Taller towers reach farther; with β = 0 or z = 0 the range is the
        base one. The same function is reused by the danger estimation of
        point 6 ("each soldier s that reaches q").
    Raises:
        TypeError / ValueError: if a value is out of its domain.
    """
    base = validate_positive(base_range, "base_range")
    z = validate_non_negative(height, "height")
    factor = validate_non_negative(beta, "beta")
    return base * (1 + factor * z)
