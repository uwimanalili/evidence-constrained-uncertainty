import pytest

from app.models.qualification import QualificationStatus
from app.models.uncertainty import UncertaintyRepresentation
from app.services.qualification_engine import QualificationEngine


@pytest.fixture
def engine() -> QualificationEngine:
    return QualificationEngine()


def test_complete_bounds_are_admissible(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={
            "lower_bound": 0,
            "upper_bound": 100,
        },
    )

    assert result.status == QualificationStatus.ADMISSIBLE


def test_missing_all_bounds_is_unresolved(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={},
    )

    assert result.status == QualificationStatus.UNRESOLVED


def test_partially_supported_gaussian_is_conditional(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.GAUSSIAN,
        evidence={
            "distributional_form": "gaussian",
        },
    )

    assert result.status == QualificationStatus.CONDITIONAL


def test_contradicted_gaussian_assumption_is_unjustified(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.GAUSSIAN,
        evidence={
            "distributional_form": "gaussian",
            "estimated_mean": 10,
            "estimated_standard_deviation": 2,
        },
        contradicted_evidence_keys={"distributional_form"},
    )

    assert result.status == QualificationStatus.UNJUSTIFIED


def test_result_contains_missing_evidence_trace(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={
            "lower_bound": 0,
        },
    )

    assessment = result.assessments[0]

    assert "upper_bound" in assessment.missing_evidence_keys
    assert "lower_bound" in assessment.available_evidence_keys


def test_semantic_alternatives_are_admissible_when_both_definitions_exist(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.SEMANTIC_ALTERNATIVES,
        evidence={
            "definition_a": "All registered cases",
            "definition_b": "Laboratory-confirmed cases",
        },
    )

    assert result.status == QualificationStatus.ADMISSIBLE