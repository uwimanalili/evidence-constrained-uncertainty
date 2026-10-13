"""Unit tests for the per-assumption evidence validators."""

import math

import pytest

from app.services import validators as v


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (3, True),
        (2.5, True),
        (-1, True),
        (True, False),
        ("3", False),
        (None, False),
        (math.inf, False),
        (math.nan, False),
    ],
)
def test_is_finite_number(value: object, expected: bool) -> None:
    assert v.is_finite_number(value) is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, False),
        ("", False),
        ("   ", False),
        ([], False),
        ({}, False),
        (0, True),
        (False, True),
        ("text", True),
        ([1], True),
    ],
)
def test_is_present_treats_empty_values_as_missing(
    value: object, expected: bool
) -> None:
    assert v.is_present(value) is expected


@pytest.mark.parametrize("form", ["gaussian", "Normal", " GAUSSIAN "])
def test_gaussian_form_labels_accepted(form: str) -> None:
    assert v.validate_distributional_form({"distributional_form": form}) is None


@pytest.mark.parametrize("form", ["banana", "lognormal", 42])
def test_other_forms_rejected(form: object) -> None:
    assert v.validate_distributional_form({"distributional_form": form})


@pytest.mark.parametrize(
    ("mean", "std", "fragment"),
    [
        ("x", 1, "estimated_mean"),
        (10, "y", "finite number"),
        (10, 0, "greater than zero"),
        (10, -5, "greater than zero"),
    ],
)
def test_invalid_gaussian_parameters(mean: object, std: object, fragment: str) -> None:
    problem = v.validate_gaussian_parameters(
        {"estimated_mean": mean, "estimated_standard_deviation": std}
    )
    assert problem and fragment in problem


def test_valid_gaussian_parameters() -> None:
    evidence = {"estimated_mean": -3.5, "estimated_standard_deviation": 0.1}
    assert v.validate_gaussian_parameters(evidence) is None


def test_history_requires_minimum_length() -> None:
    too_short = [1.0] * (v.MIN_HISTORICAL_OBSERVATIONS - 1)
    problem = v.validate_comparable_history(
        {"historical_observations": too_short, "comparability_basis": "same site"}
    )
    assert problem and "Insufficient history" in problem


def test_history_must_be_numeric_list() -> None:
    problem = v.validate_comparable_history(
        {"historical_observations": [1, "two", 3], "comparability_basis": "x"}
    )
    assert problem and "list of finite numbers" in problem


def test_history_basis_must_be_text() -> None:
    problem = v.validate_comparable_history(
        {
            "historical_observations": [1] * v.MIN_HISTORICAL_OBSERVATIONS,
            "comparability_basis": 7,
        }
    )
    assert problem and "comparability_basis" in problem


def test_valid_history() -> None:
    evidence = {
        "historical_observations": list(range(v.MIN_HISTORICAL_OBSERVATIONS)),
        "comparability_basis": "Same facilities, same definition, 2024-2026.",
    }
    assert v.validate_comparable_history(evidence) is None


@pytest.mark.parametrize(
    ("first", "second", "valid"),
    [
        ("All registered cases", "Laboratory-confirmed cases", True),
        ("Cases", " cases ", False),
        ("Cases", 3, False),
    ],
)
def test_semantic_alternatives(first: object, second: object, valid: bool) -> None:
    problem = v.validate_semantic_alternatives(
        {"definition_a": first, "definition_b": second}
    )
    assert (problem is None) is valid


@pytest.mark.parametrize(
    ("age", "rate", "valid"),
    [
        (14, 0.03, True),
        (0, 0, True),
        (-1, 0.03, False),
        (14, -0.1, False),
        ("old", 0.03, False),
    ],
)
def test_temporal_dynamics(age: object, rate: object, valid: bool) -> None:
    problem = v.validate_temporal_dynamics({"age": age, "change_rate_bound": rate})
    assert (problem is None) is valid
