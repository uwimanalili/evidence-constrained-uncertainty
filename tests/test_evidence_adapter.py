"""Tests for translating QualityEvidence records into an evidence profile."""

from app.models.evidence import EvidenceSource, EvidenceType, QualityEvidence
from app.services.evidence_adapter import build_profile


def make(
    evidence_type: EvidenceType,
    system: str = "monitor",
    observed_value: object = None,
    **fields: object,
) -> QualityEvidence:
    return QualityEvidence(
        evidence_type=evidence_type,
        observed_value=observed_value,
        source=EvidenceSource(system=system),
        **fields,
    )


def test_context_keys_become_evidence_keys() -> None:
    profile = build_profile(
        [
            make(
                EvidenceType.SEMANTIC_INCONSISTENCY,
                context={"definition_a": "A", "definition_b": "B"},
            )
        ]
    )
    assert profile.evidence == {"definition_a": "A", "definition_b": "B"}


def test_staleness_value_becomes_age() -> None:
    profile = build_profile([make(EvidenceType.STALENESS, observed_value=14)])
    assert profile.evidence["age"] == 14


def test_completeness_value_becomes_ratio() -> None:
    profile = build_profile([make(EvidenceType.COMPLETENESS, observed_value=0.72)])
    assert profile.evidence["completeness_ratio"] == 0.72


def test_explicit_context_takes_precedence_over_derived_key() -> None:
    profile = build_profile(
        [make(EvidenceType.STALENESS, observed_value=14, context={"age": 2})]
    )
    assert profile.evidence["age"] == 2


def test_non_numeric_observed_value_is_not_derived() -> None:
    profile = build_profile([make(EvidenceType.STALENESS, observed_value="old")])
    assert "age" not in profile.evidence


def test_conflicting_values_become_contradictions() -> None:
    profile = build_profile(
        [
            make(EvidenceType.STALENESS, system="a", observed_value=14),
            make(EvidenceType.STALENESS, system="b", observed_value=30),
        ]
    )
    assert "age" in profile.contradicted_evidence_keys
    assert len(profile.conflicts) == 1
    assert "'age'" in profile.conflicts[0]


def test_agreeing_values_are_not_conflicts() -> None:
    profile = build_profile(
        [
            make(EvidenceType.STALENESS, system="a", observed_value=14),
            make(EvidenceType.STALENESS, system="b", observed_value=14),
        ]
    )
    assert profile.contradicted_evidence_keys == set()
    assert profile.sources == ["a", "b"]


def test_explicit_contradictions_and_limitations_are_collected() -> None:
    profile = build_profile(
        [
            make(
                EvidenceType.COMPLETENESS,
                contradicts=["distributional_form"],
                limitations=["Mechanism unknown."],
            ),
            make(EvidenceType.COMPLETENESS, limitations=["Small sample."]),
        ]
    )
    assert profile.contradicted_evidence_keys == {"distributional_form"}
    assert profile.limitations == ["Mechanism unknown.", "Small sample."]
    assert profile.sources == ["monitor"]
