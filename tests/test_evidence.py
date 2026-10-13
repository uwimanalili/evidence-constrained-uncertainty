import pytest
from pydantic import ValidationError

from app.models.evidence import EvidenceSource, EvidenceType, QualityEvidence


def test_create_completeness_evidence() -> None:
    evidence = QualityEvidence(
        evidence_type=EvidenceType.COMPLETENESS,
        observed_value=0.72,
        context={
            "expected_units": 100,
            "reporting_units": 72,
            "reporting_period": "2026-09",
        },
        supporting_observations=[
            "28 expected reporting units did not report."
        ],
        source=EvidenceSource(
            system="synthetic_reporting_monitor",
            reference="scenario-completeness-001",
        ),
        limitations=[
            "Reason for non-reporting is unknown.",
            "Missingness mechanism is unknown.",
        ],
    )

    assert evidence.evidence_type == EvidenceType.COMPLETENESS
    assert evidence.observed_value == 0.72
    assert evidence.context["expected_units"] == 100
    assert len(evidence.limitations) == 2


def test_supports_staleness_evidence() -> None:
    evidence = QualityEvidence(
        evidence_type=EvidenceType.STALENESS,
        observed_value=14,
        context={"unit": "days"},
        source=EvidenceSource(system="synthetic_freshness_monitor"),
        limitations=["Current rate of change is unknown."],
    )

    assert evidence.evidence_type == EvidenceType.STALENESS
    assert evidence.observed_value == 14


def test_supports_semantic_inconsistency_evidence() -> None:
    evidence = QualityEvidence(
        evidence_type=EvidenceType.SEMANTIC_INCONSISTENCY,
        observed_value=True,
        context={
            "definition_a": "All registered cases",
            "definition_b": "Laboratory-confirmed cases",
        },
        source=EvidenceSource(system="synthetic_metadata_monitor"),
        limitations=["No authoritative definition has been selected."],
    )

    assert evidence.evidence_type == EvidenceType.SEMANTIC_INCONSISTENCY
    assert evidence.observed_value is True


def test_source_system_cannot_be_empty() -> None:
    with pytest.raises(ValidationError):
        EvidenceSource(system="")
