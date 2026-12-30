"""Calculate a student's total score, percentage, and pass/fail status."""

import math
from decimal import Decimal, InvalidOperation


def _as_decimal(value, name):
    """Convert supported numeric input to Decimal without accepting strings or booleans."""
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise TypeError(f"{name} must be a number, not {type(value).__name__}.")

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{name} must be a finite number.") from None

    if not number.is_finite():
        raise ValueError(f"{name} must be a finite number.")
    return number


def calculate_grade(assessments, passing_percentage):
    """Calculate grade details from an iterable of (obtained, maximum) score pairs.

    ``passing_percentage`` is required: grading policies differ between
    institutions, so no default threshold is assumed.

    Returns a dictionary containing ``total_obtained``, ``total_maximum``,
    ``percentage``, and ``status``. Scores and passing percentage may be integers,
    floats, or Decimal values; booleans and numeric strings are not accepted
    (TypeError). Out-of-range or non-finite values raise ValueError.
    """
    try:
        assessment_iterator = iter(assessments)
    except TypeError:
        raise TypeError("Assessments must be an iterable of score pairs.") from None

    passing = _as_decimal(passing_percentage, "Passing percentage")
    if not Decimal("0") <= passing <= Decimal("100"):
        raise ValueError("Passing percentage must be between 0 and 100 inclusive.")

    total_obtained = Decimal("0")
    total_maximum = Decimal("0")
    assessment_count = 0

    for assessment_count, assessment in enumerate(assessment_iterator, start=1):
        try:
            obtained_value, maximum_value = assessment
        except (TypeError, ValueError):
            raise ValueError(
                f"Assessment {assessment_count} must contain exactly two values: "
                "obtained score and maximum score."
            ) from None

        obtained = _as_decimal(obtained_value, f"Assessment {assessment_count} obtained score")
        maximum = _as_decimal(maximum_value, f"Assessment {assessment_count} maximum score")

        if maximum <= 0:
            raise ValueError(f"Assessment {assessment_count} maximum score must be positive.")
        if obtained < 0:
            raise ValueError(f"Assessment {assessment_count} obtained score cannot be negative.")
        if obtained > maximum:
            raise ValueError(
                f"Assessment {assessment_count} obtained score cannot exceed its maximum score."
            )

        total_obtained += obtained
        total_maximum += maximum

    if assessment_count == 0:
        raise ValueError("At least one assessment is required.")

    percentage = total_obtained * Decimal("100") / total_maximum
    status = (
        "Pass"
        if total_obtained * Decimal("100") >= passing * total_maximum
        else "Fail"
    )

    result = {
        "total_obtained": float(total_obtained),
        "total_maximum": float(total_maximum),
        "percentage": float(percentage),
        "status": status,
    }
    if not all(math.isfinite(result[key]) for key in ("total_obtained", "total_maximum")):
        raise ValueError("Total scores are too large to represent.")
    return result
