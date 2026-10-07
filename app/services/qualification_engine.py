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
    """Evaluates whether available evidence satisfies the evidential
    obligations of a candidate uncertainty representation.
    """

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
            key
            for key, value in evidence.items()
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
            elif not missing:
                support = EvidenceSupport.SUPPORTED
                explanation = (
                    "All required evidence keys are available for "
                    f"'{assumption.key}'."
                )
            else:
                support = EvidenceSupport.UNKNOWN
                explanation = (
                    "Evidence is insufficient to assess "
                    f"'{assumption.key}'. Missing: "
                    + ", ".join(sorted(missing))
                    + "."
                )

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
                "At least one required evidential obligation is explicitly "
                "contradicted."
            ),
        }

        return explanations[status]