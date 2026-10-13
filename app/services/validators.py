"""Evidence validators for ECUQ assumptions.

Each validator receives the evidence dictionary for one qualification
request. It is only called once every required evidence key for its
assumption is present, so it may index those keys directly.

A validator returns ``None`` when the evidence is acceptable, or a short
human-readable reason when the evidence exists but undermines the
assumption. The engine turns such a reason into an UNSUPPORTED
assessment.

Validators perform structural checks only (types, ranges, internal
consistency). They do not run statistical tests; that scope limit is
deliberate and documented in docs/DESIGN_AND_TESTING.md.
"""

import math
from collections.abc import Callable
from typing import Any

EvidenceValidator = Callable[[dict[str, Any]], str | None]

#: Minimum number of historical observations accepted as a basis for an
#: empirical distribution. Configurable design threshold, not a statistical
#: guarantee of adequacy.
MIN_HISTORICAL_OBSERVATIONS = 5

#: Labels accepted as describing a Gaussian distributional form.
GAUSSIAN_FORM_LABELS = {"gaussian", "normal"}


def is_finite_number(value: Any) -> bool:
    """Return True for real, finite numbers (booleans are rejected)."""
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
    )


def is_present(value: Any) -> bool:
    """Return True when a value counts as available evidence.

    ``None``, blank strings and empty collections are treated as missing,
    because they carry no evidential content.
    """
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip() != ""
    if isinstance(value, (list, tuple, set, dict)):
        return len(value) > 0
    return True


def validate_distributional_form(evidence: dict[str, Any]) -> str | None:
    form = evidence["distributional_form"]
    if not isinstance(form, str) or form.strip().lower() not in (
        GAUSSIAN_FORM_LABELS
    ):
        return (
            "Evidence describes the distributional form as "
            f"{form!r}, which does not support a Gaussian representation."
        )
    return None


def validate_gaussian_parameters(evidence: dict[str, Any]) -> str | None:
    mean = evidence["estimated_mean"]
    std = evidence["estimated_standard_deviation"]

    if not is_finite_number(mean):
        return "Invalid parameters: estimated_mean must be a finite number."
    if not is_finite_number(std):
        return (
            "Invalid parameters: estimated_standard_deviation must be "
            "a finite number."
        )
    if std <= 0:
        return (
            "Invalid parameters: estimated_standard_deviation must be "
            "greater than zero."
        )
    return None


def validate_comparable_history(evidence: dict[str, Any]) -> str | None:
    history = evidence["historical_observations"]
    basis = evidence["comparability_basis"]

    if not isinstance(history, list) or not all(
        is_finite_number(item) for item in history
    ):
        return (
            "Invalid history: historical_observations must be a list "
            "of finite numbers."
        )
    if len(history) < MIN_HISTORICAL_OBSERVATIONS:
        return (
            f"Insufficient history: {len(history)} observation(s) "
            f"provided; at least {MIN_HISTORICAL_OBSERVATIONS} are required."
        )
    if not isinstance(basis, str):
        return "Invalid comparability_basis: a text justification is required."
    return None


def validate_bounds(evidence: dict[str, Any]) -> str | None:
    lower = evidence["lower_bound"]
    upper = evidence["upper_bound"]

    for name, value in (("lower_bound", lower), ("upper_bound", upper)):
        if not is_finite_number(value):
            return f"Invalid interval: {name} must be a finite number."

    if lower > upper:
        return (
            "Invalid interval: lower_bound must be less than "
            "or equal to upper_bound."
        )
    return None


def validate_semantic_alternatives(evidence: dict[str, Any]) -> str | None:
    first = evidence["definition_a"]
    second = evidence["definition_b"]

    if not isinstance(first, str) or not isinstance(second, str):
        return "Invalid definitions: definition_a and definition_b must be text."

    if first.strip().casefold() == second.strip().casefold():
        return (
            "The two definitions are identical, so there is no semantic "
            "conflict to represent."
        )
    return None


def validate_temporal_dynamics(evidence: dict[str, Any]) -> str | None:
    age = evidence["age"]
    rate = evidence["change_rate_bound"]

    if not is_finite_number(age) or age < 0:
        return "Invalid temporal evidence: age must be a non-negative number."
    if not is_finite_number(rate) or rate < 0:
        return (
            "Invalid temporal evidence: change_rate_bound must be a "
            "non-negative number."
        )
    return None
