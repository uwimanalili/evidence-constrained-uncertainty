
import math
from typing import Any

from app.models.qualification import (
    AssumptionAssessment,
    EvidenceSupport,
    QualificationResult,
    QualificationStatus,
)
from app.models.uncertainty import UncertaintyRepresentation
from app.services.assumption_registry import AssumptionRegistry


class QualificationEngine:
    """Assess whether evidence supports a proposed uncertainty representation."""

    def __init__(self, registry: AssumptionRegistry | None = None) -> None:
        self.registry = registry or AssumptionRegistry()

    def qualify(
        self,
        representation: UncertaintyRepresentation,
        evidence: dict[str, Any],
        contradicted_evidence_keys: set[str] | None = None,
    ) -> QualificationResult:
        requirements = self.registry.get(representation)
        contradicted = contradicted_evidence_keys or set()

        available_keys = {
            key for key, value in evidence.items()
            if value is not None
        }

        assessments: list[AssumptionAssessment] = []

        for assumption in requirements.assumptions:
            required = assumption.required_evidence_keys
            missing = required - available_keys
            contradicted_required = required & contradicted

            if contradicted_required:
                support = EvidenceSupport.UNSUPPORTED
                explanation = (
                    "Required evidence is explicitly contradicted: "
                    + ", ".join(sorted(contradicted_required))
                    + "."
                )
            elif missing:
                support = EvidenceSupport.UNKNOWN
                explanation = (
                    f"Evidence is insufficient to assess '{assumption.key}'. "
                    "Missing: " + ", ".join(sorted(missing)) + "."
                )
            else:
                support = EvidenceSupport.SUPPORTED
                explanation = (
                    "All required evidence keys are available for "
                    f"'{assumption.key}'."
                )

                if representation.value == "bounded_interval":
                    validation_error = self._validate_interval(evidence)

                    if validation_error:
                        support = EvidenceSupport.UNSUPPORTED
                        explanation = validation_error

            assessments.append(
                AssumptionAssessment(
                    assumption_key=assumption.key,
                    support=support,
                    required_evidence_keys=required,
                    available_evidence_keys=required & available_keys,
                    missing_evidence_keys=missing,
                    explanation=explanation,
                )
            )

        status = self._derive_status(assessments)

        return QualificationResult(
            representation=representation,
            status=status,
            assessments=assessments,
            explanation=self._overall_explanation(status),
        )

    @staticmethod
    def _validate_interval(evidence: dict[str, Any]) -> str | None:
        lower = evidence["lower_bound"]
        upper = evidence["upper_bound"]

        for name, value in (
            ("lower_bound", lower),
            ("upper_bound", upper),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                return (
                    f"Invalid interval: {name} must be a finite number."
                )

        if lower > upper:
            return (
                "Invalid interval: lower_bound must be less than "
                "or equal to upper_bound."
            )

        return None

    @staticmethod
    def _derive_status(
        assessments: list[AssumptionAssessment],
    ) -> QualificationStatus:
        supports = {assessment.support for assessment in assessments}

        if EvidenceSupport.UNSUPPORTED in supports:
            return QualificationStatus.UNJUSTIFIED

        if supports == {EvidenceSupport.SUPPORTED}:
            return QualificationStatus.ADMISSIBLE

        if (
            EvidenceSupport.SUPPORTED in supports
            and EvidenceSupport.UNKNOWN in supports
        ):
            return QualificationStatus.CONDITIONAL

        return QualificationStatus.UNRESOLVED

    @staticmethod
    def _overall_explanation(status: QualificationStatus) -> str:
        explanations = {
            QualificationStatus.ADMISSIBLE: (
                "All registered evidential obligations are supported."
            ),
            QualificationStatus.CONDITIONAL: (
                "Some evidential obligations are supported, while others "
                "remain unresolved."
            ),
            QualificationStatus.UNRESOLVED: (
                "Available evidence is insufficient to justify or reject "
                "the candidate representation."
            ),
            QualificationStatus.UNJUSTIFIED: (
                "At least one required evidential obligation is "
                "contradicted or invalid."
            ),
        }

        return explanations[status]
