"""Synthetic demonstration scenarios.

All values are invented for illustration; no real data is used.
Each scenario exercises a different data-quality problem so that the
demonstration shows every qualification outcome.
"""

from app.models.api import AssessmentRequest, Scenario
from app.models.evidence import EvidenceSource, EvidenceType, QualityEvidence

SCENARIOS: list[Scenario] = [
    Scenario(
        id="completeness",
        title="Incomplete monthly reporting",
        description=(
            "28 of 100 facilities did not report. The reported total gives "
            "a lower bound and facility capacity gives an upper bound. "
            "Mean and spread can be estimated, but nothing shows that the "
            "missing values follow a Gaussian shape."
        ),
        request=AssessmentRequest(
            evidence=[
                QualityEvidence(
                    evidence_type=EvidenceType.COMPLETENESS,
                    observed_value=0.72,
                    context={
                        "expected_units": 100,
                        "reporting_units": 72,
                        "lower_bound": 1840,
                        "upper_bound": 2600,
                        "estimated_mean": 2150,
                        "estimated_standard_deviation": 180,
                    },
                    source=EvidenceSource(
                        system="synthetic_reporting_monitor",
                        reference="scenario-completeness-001",
                    ),
                    limitations=["Missingness mechanism is unknown."],
                )
            ]
        ),
    ),
    Scenario(
        id="staleness",
        title="Stale dataset with known change rate",
        description=(
            "The latest value is 14 days old, and historical monitoring "
            "bounds how fast it can change per day."
        ),
        request=AssessmentRequest(
            evidence=[
                QualityEvidence(
                    evidence_type=EvidenceType.STALENESS,
                    observed_value=14,
                    context={"unit": "days", "change_rate_bound": 0.03},
                    source=EvidenceSource(system="synthetic_freshness_monitor"),
                    limitations=["Change-rate bound is based on past behaviour."],
                )
            ]
        ),
    ),
    Scenario(
        id="semantic",
        title="Two conflicting case definitions",
        description=(
            "Two integrated sources count 'cases' differently and no "
            "authoritative definition has been chosen."
        ),
        request=AssessmentRequest(
            evidence=[
                QualityEvidence(
                    evidence_type=EvidenceType.SEMANTIC_INCONSISTENCY,
                    observed_value=True,
                    context={
                        "definition_a": "All registered cases",
                        "definition_b": "Laboratory-confirmed cases",
                    },
                    source=EvidenceSource(system="synthetic_metadata_monitor"),
                    limitations=["No authoritative definition has been selected."],
                )
            ]
        ),
    ),
    Scenario(
        id="conflict",
        title="Monitors disagree about data age",
        description=(
            "Two freshness monitors report different ages for the same "
            "dataset, and a normality check rejected the Gaussian form."
        ),
        request=AssessmentRequest(
            evidence=[
                QualityEvidence(
                    evidence_type=EvidenceType.STALENESS,
                    observed_value=14,
                    context={"change_rate_bound": 0.03},
                    source=EvidenceSource(system="freshness_monitor_a"),
                ),
                QualityEvidence(
                    evidence_type=EvidenceType.STALENESS,
                    observed_value=30,
                    source=EvidenceSource(system="freshness_monitor_b"),
                    contradicts=["distributional_form"],
                    limitations=["Monitors use different refresh schedules."],
                ),
            ]
        ),
    ),
]


def get_scenario(scenario_id: str) -> Scenario | None:
    return next((s for s in SCENARIOS if s.id == scenario_id), None)
