"""Independent tests for the Student Grade Calculator, based on specification.md.

The suite can run against either implementation:

    pytest -v                                         # grade_calculator_corrected.py
    GRADE_MODULE=original pytest -v                   # Copilot's preserved original (bash)
    $env:GRADE_MODULE="original"; pytest -v           # same, PowerShell

All data is synthetic.
"""

import importlib
import math
import os
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent

if os.environ.get("GRADE_MODULE") == "original":
    sys.path.insert(0, str(HERE / "original_copilot_output"))
    gc = importlib.import_module("grade_calculator_copilot_original")
else:
    sys.path.insert(0, str(HERE))
    gc = importlib.import_module("grade_calculator_corrected")

calculate_grade = gc.calculate_grade

EXAMPLE = [(18, 20), (15, 20), (40, 60)]  # assignment, quiz, final exam (synthetic)


# --- Normal calculation -------------------------------------------------------

def test_normal_scores_example_from_specification():
    result = calculate_grade(EXAMPLE, 50)
    assert result["total_obtained"] == 73
    assert result["total_maximum"] == 100
    assert result["percentage"] == pytest.approx(73.0)
    assert result["status"] == "Pass"


def test_decimal_scores():
    result = calculate_grade([(17.5, 20), (12.25, 20)], 50)
    assert result["total_obtained"] == pytest.approx(29.75)
    assert result["total_maximum"] == pytest.approx(40)
    assert result["percentage"] == pytest.approx(74.375)
    assert result["status"] == "Pass"


def test_non_terminating_percentage():
    result = calculate_grade([(2, 3)], 50)
    assert result["percentage"] == pytest.approx(200 / 3)
    assert result["status"] == "Pass"


def test_custom_passing_percentage_changes_status():
    assert calculate_grade(EXAMPLE, 75)["status"] == "Fail"
    assert calculate_grade(EXAMPLE, 73)["status"] == "Pass"


# --- Threshold boundaries -----------------------------------------------------

def test_exactly_at_passing_threshold_is_pass():
    assert calculate_grade([(50, 100)], 50)["status"] == "Pass"


def test_slightly_below_threshold_is_fail():
    assert calculate_grade([(49.99, 100)], 50)["status"] == "Fail"


def test_slightly_above_threshold_is_pass():
    assert calculate_grade([(50.01, 100)], 50)["status"] == "Pass"


def test_below_threshold_not_rounded_up():
    # 99/200 = 49.5% must not be rounded to 50% and classified as Pass.
    assert calculate_grade([(99, 200)], 50)["status"] == "Fail"


def test_float_rounding_does_not_flip_exact_threshold():
    # In plain float arithmetic 0.7 + 0.1 == 0.7999999999999999, which would give
    # 39.99999...% and wrongly Fail at a 40% threshold. The true value is exactly 40%.
    assert calculate_grade([(0.7, 1), (0.1, 1)], 40)["status"] == "Pass"


def test_threshold_limits_0_and_100_are_valid():
    assert calculate_grade([(0, 10)], 0)["status"] == "Pass"
    assert calculate_grade([(10, 10)], 100)["status"] == "Pass"
    assert calculate_grade([(9.5, 10)], 100)["status"] == "Fail"


# --- Invalid values (ValueError) ----------------------------------------------

def test_empty_assessments_rejected():
    with pytest.raises(ValueError):
        calculate_grade([], 50)


def test_negative_score_rejected():
    with pytest.raises(ValueError):
        calculate_grade([(-1, 20), (15, 20)], 50)


def test_score_above_maximum_rejected():
    with pytest.raises(ValueError):
        calculate_grade([(21, 20)], 50)


def test_zero_total_maximum_does_not_divide_by_zero():
    with pytest.raises(ValueError):
        calculate_grade([(0, 0)], 50)


@pytest.mark.parametrize("threshold", [-1, -0.01, 100.01, 150, float("nan"), float("inf")])
def test_invalid_passing_percentage_value_rejected(threshold):
    with pytest.raises(ValueError):
        calculate_grade(EXAMPLE, threshold)


@pytest.mark.parametrize("bad", [float("nan"), float("inf")])
def test_non_finite_score_rejected(bad):
    with pytest.raises(ValueError):
        calculate_grade([(bad, 20)], 50)


def test_malformed_assessment_pair_rejected():
    with pytest.raises(ValueError):
        calculate_grade([(18,)], 50)


# --- Invalid types (TypeError) ------------------------------------------------
# The specification asks for a "clear error" for missing and non-numeric values.
# Python's convention (and the built-in functions) signal a value of the wrong
# type with TypeError, so the tests expect TypeError here.

@pytest.mark.parametrize("bad", ["18", None, True])
def test_wrong_type_score_raises_type_error(bad):
    with pytest.raises(TypeError):
        calculate_grade([(bad, 20)], 50)


@pytest.mark.parametrize("bad", ["50", None, True])
def test_wrong_type_passing_percentage_raises_type_error(bad):
    with pytest.raises(TypeError):
        calculate_grade(EXAMPLE, bad)


def test_non_iterable_assessments_raises_type_error():
    with pytest.raises(TypeError):
        calculate_grade(None, 50)


def test_wrong_type_score_is_not_treated_as_zero():
    # Even if a TypeError/ValueError choice differs, a missing score must never be
    # silently counted as 0.
    with pytest.raises((TypeError, ValueError)):
        calculate_grade([(None, 20), (20, 20)], 50)


# --- Grading policy must be explicit ------------------------------------------

def test_passing_percentage_must_be_supplied():
    # The specification states the module must not assume one grading policy.
    # A silent default (e.g. 50%) is such an assumption, so omitting it is an error.
    with pytest.raises(TypeError):
        calculate_grade(EXAMPLE)


# --- Output integrity ---------------------------------------------------------

def test_outputs_are_finite_numbers():
    # Very large (synthetic) maxima must not produce infinite totals.
    try:
        result = calculate_grade([(1e308, 1e308), (1e308, 1e308)], 50)
    except (ValueError, OverflowError):
        return  # rejecting unrepresentable totals is acceptable
    assert math.isfinite(result["total_obtained"])
    assert math.isfinite(result["total_maximum"])


def test_accepts_any_iterable_of_pairs():
    result = calculate_grade(((x, 10) for x in [5, 6]), 50)
    assert result["total_obtained"] == 11
    assert result["percentage"] == pytest.approx(55.0)
