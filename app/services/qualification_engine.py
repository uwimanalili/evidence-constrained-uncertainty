from typing import Any

from app.models.qualification import (
    AssumptionAssessment,
    EvidenceSupport,
    QualificationResult,
    QualificationStatus,
)
from app.models.uncertainty import (
    AssumptionRequirement,
    UncertaintyRepresentation,
)
from app.services.assumption_registry import AssumptionRegistry
from app.services.validators import is_present


class QualificationEngine:
    """Assess whether evidence supports a proposed uncertainty representation.

    For every assumption registered for the representation, the engine
    applies the same three-step rule:

    1. A required evidence key explicitly marked as contradicted makes the
       assumption UNSUPPORTED.
    2. Otherwise, a missing (or empty) required key makes it UNKNOWN.
    3. Otherwise, the assumption's registered validator runs; a reported
       problem makes it UNSUPPORTED, and a clean result makes it SUPPORTED.

    The engine contains no representation-specific logic: that lives in
    the AssumptionRegistry and its validators.
    """

    def __init__(self, registry: AssumptionRegistry | None = None) -> None:
        self.registry = registry or AssumptionRegistry()

    def qualify(
        self,
        representation: UncertaintyRepresentation,
        evidence: dict[str, Any],
        contradicted_evidence_keys: set[str] | None = None,
        report_unused_contradictions: bool = True,
    ) -> QualificationResult:
        requirements = self.registry.get(representation)
        contradicted = contradicted_evidence_keys or set()

        available_keys = {
            key for key, value in evidence.items() if is_present(value)
        }

        assessments = [
            self._assess(
                representation, assumption, evidence, available_keys, contradicted
            )
            for assumption in requirements.assumptions
        ]

        status = self._derive_status(assessments)

        return QualificationResult(
            representation=representation,
            status=status,
            assessments=assessments,
            explanation=self._overall_explanation(status),
            next_steps=self._next_steps(assessments),
            warnings=(
                self._unused_contradiction_warnings(
                    requirements.assumptions, contradicted
                )
                if report_unused_contradictions
                else []
            ),
        )

    def _assess(
        self,
        representation: UncertaintyRepresentation,
        assumption: AssumptionRequirement,
        evidence: dict[str, Any],
        available_keys: set[str],
        contradicted: set[str],
    ) -> AssumptionAssessment:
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
            validator = self.registry.validator_for(
                representation, assumption.key
            )
            problem = validator(evidence) if validator else None

            if problem:
                support = EvidenceSupport.UNSUPPORTED
                explanation = problem
            else:
                support = EvidenceSupport.SUPPORTED
                explanation = (
                    "All required evidence is available and valid for "
                    f"'{assumption.key}'."
                )

        return AssumptionAssessment(
            assumption_key=assumption.key,
            support=support,
            required_evidence_keys=required,
            available_evidence_keys=required & available_keys,
            missing_evidence_keys=missing,
            contradicted_evidence_keys=contradicted_required,
            explanation=explanation,
        )

    @staticmethod
    def _next_steps(assessments: list[AssumptionAssessment]) -> list[str]:
        """Turn each unmet assumption into a concrete action.

        Missing evidence becomes "provide ..."; contradicted evidence becomes
        "resolve ..."; invalid evidence becomes "correct ...". An admissible
        result has no next steps.
        """
        steps: list[str] = []
        for assessment in assessments:
            name = assessment.assumption_key.replace("_", " ")
            if assessment.support == EvidenceSupport.UNKNOWN:
                steps.append(
                    f"Provide evidence for {name}: "
                    + ", ".join(sorted(assessment.missing_evidence_keys))
                    + "."
                )
            elif assessment.support == EvidenceSupport.UNSUPPORTED:
                if assessment.contradicted_evidence_keys:
                    steps.append(
                        f"Resolve the contradicted evidence for {name} ("
                        + ", ".join(sorted(assessment.contradicted_evidence_keys))
                        + "), or choose a representation that does not rely on it."
                    )
                else:
                    steps.append(
                        f"Correct the evidence for {name}. "
                        + assessment.explanation
                    )
        return steps

    @staticmethod
    def _unused_contradiction_warnings(
        assumptions: list[AssumptionRequirement],
        contradicted: set[str],
    ) -> list[str]:
        used_keys = set().union(
            *(assumption.required_evidence_keys for assumption in assumptions)
        )
        unused = contradicted - used_keys
        if not unused:
            return []
        return [
            "Contradicted evidence keys not used by this representation "
            "were ignored: " + ", ".join(sorted(unused)) + "."
        ]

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
