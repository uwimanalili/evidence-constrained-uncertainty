import pytest

from app.models.qualification import QualificationStatus
from app.models.uncertainty import UncertaintyRepresentation
from app.services.assumption_registry import AssumptionRegistry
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


# --- Evidence validity: present but invalid evidence must not pass ------


@pytest.mark.parametrize(
    ("representation", "evidence"),
    [
        (
            UncertaintyRepresentation.GAUSSIAN,
            {
                "distributional_form": "gaussian",
                "estimated_mean": 10,
                "estimated_standard_deviation": -5,
            },
        ),
        (
            UncertaintyRepresentation.GAUSSIAN,
            {
                "distributional_form": "banana",
                "estimated_mean": "x",
                "estimated_standard_deviation": "y",
            },
        ),
        (
            UncertaintyRepresentation.SEMANTIC_ALTERNATIVES,
            {"definition_a": "cases", "definition_b": "cases"},
        ),
        (
            UncertaintyRepresentation.TEMPORAL_INTERVAL,
            {"age": -14, "change_rate_bound": -1},
        ),
    ],
)
def test_invalid_evidence_is_unjustified(
    engine: QualificationEngine,
    representation: UncertaintyRepresentation,
    evidence: dict,
) -> None:
    result = engine.qualify(representation, evidence=evidence)

    assert result.status == QualificationStatus.UNJUSTIFIED


@pytest.mark.parametrize(
    ("representation", "evidence"),
    [
        (
            UncertaintyRepresentation.SEMANTIC_ALTERNATIVES,
            {"definition_a": "", "definition_b": "   "},
        ),
        (
            UncertaintyRepresentation.EMPIRICAL_DISTRIBUTION,
            {"historical_observations": [], "comparability_basis": ""},
        ),
    ],
)
def test_empty_evidence_counts_as_missing(
    engine: QualificationEngine,
    representation: UncertaintyRepresentation,
    evidence: dict,
) -> None:
    result = engine.qualify(representation, evidence=evidence)

    assert result.status == QualificationStatus.UNRESOLVED
    assert result.assessments[0].missing_evidence_keys == set(evidence)


def test_valid_evidence_for_every_representation_is_admissible(
    engine: QualificationEngine,
) -> None:
    valid = {
        UncertaintyRepresentation.GAUSSIAN: {
            "distributional_form": "normal",
            "estimated_mean": 0,
            "estimated_standard_deviation": 1,
        },
        UncertaintyRepresentation.EMPIRICAL_DISTRIBUTION: {
            "historical_observations": [1, 2, 3, 4, 5],
            "comparability_basis": "Same reporting process.",
        },
        UncertaintyRepresentation.BOUNDED_INTERVAL: {
            "lower_bound": 0,
            "upper_bound": 1,
        },
        UncertaintyRepresentation.SEMANTIC_ALTERNATIVES: {
            "definition_a": "A",
            "definition_b": "B",
        },
        UncertaintyRepresentation.TEMPORAL_INTERVAL: {
            "age": 3,
            "change_rate_bound": 0.1,
        },
    }

    for representation, evidence in valid.items():
        result = engine.qualify(representation, evidence=evidence)
        assert result.status == QualificationStatus.ADMISSIBLE, representation


def test_invalid_assessment_explains_the_problem(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.GAUSSIAN,
        evidence={
            "distributional_form": "gaussian",
            "estimated_mean": 10,
            "estimated_standard_deviation": -5,
        },
    )

    parameter_assessment = next(
        a for a in result.assessments if a.assumption_key == "parameter_estimation"
    )
    assert "greater than zero" in parameter_assessment.explanation


def test_unused_contradictions_are_warned_not_applied(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={"lower_bound": 0, "upper_bound": 1},
        contradicted_evidence_keys={"typo_key"},
    )

    assert result.status == QualificationStatus.ADMISSIBLE
    assert "typo_key" in result.warnings[0]


def test_unused_contradiction_warnings_can_be_suppressed(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={"lower_bound": 0, "upper_bound": 1},
        contradicted_evidence_keys={"typo_key"},
        report_unused_contradictions=False,
    )

    assert result.warnings == []


def test_assumption_without_validator_relies_on_presence_only() -> None:
    class NoValidatorRegistry(AssumptionRegistry):
        def validator_for(self, representation, assumption_key):  # noqa: ANN001
            return None

    engine = QualificationEngine(NoValidatorRegistry())
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={"lower_bound": 100, "upper_bound": 0},
    )

    assert result.status == QualificationStatus.ADMISSIBLE


# --- Next steps: what would make a representation admissible -------------


def test_admissible_result_has_no_next_steps(engine: QualificationEngine) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={"lower_bound": 0, "upper_bound": 1},
    )

    assert result.next_steps == []


def test_missing_evidence_becomes_provide_step(engine: QualificationEngine) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={"lower_bound": 0},
    )

    assert result.next_steps == ["Provide evidence for defensible bounds: upper_bound."]


def test_contradicted_evidence_becomes_resolve_step(
    engine: QualificationEngine,
) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={"lower_bound": 0, "upper_bound": 1},
        contradicted_evidence_keys={"upper_bound"},
    )

    assert result.assessments[0].contradicted_evidence_keys == {"upper_bound"}
    assert result.next_steps[0].startswith("Resolve the contradicted evidence")
    assert "upper_bound" in result.next_steps[0]


def test_invalid_evidence_becomes_correct_step(engine: QualificationEngine) -> None:
    result = engine.qualify(
        UncertaintyRepresentation.BOUNDED_INTERVAL,
        evidence={"lower_bound": 10, "upper_bound": 1},
    )

    assert result.next_steps[0].startswith("Correct the evidence for defensible bounds")
    assert "lower_bound must be less than" in result.next_steps[0]


def test_one_next_step_per_unmet_assumption(engine: QualificationEngine) -> None:
    result = engine.qualify(UncertaintyRepresentation.GAUSSIAN, evidence={})

    assert len(result.next_steps) == 2
