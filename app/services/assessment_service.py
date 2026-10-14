"""Assess structured evidence against candidate representations.

Shared by the ``/assess`` and ``/assess/report`` endpoints so that the
report is always produced from exactly the same logic as the on-screen
results.
"""

from app.models.api import AssessmentRequest, AssessmentResponse
from app.models.qualification import QualificationStatus
from app.models.uncertainty import UncertaintyRepresentation
from app.services.assumption_registry import AssumptionRegistry
from app.services.evidence_adapter import build_profile
from app.services.qualification_engine import QualificationEngine


class AssessmentService:
    def __init__(
        self,
        registry: AssumptionRegistry,
        engine: QualificationEngine,
    ) -> None:
        self.registry = registry
        self.engine = engine

    def assess(self, request: AssessmentRequest) -> AssessmentResponse:
        profile = build_profile(request.evidence)
        candidates = (
            request.representations or self.registry.supported_representations()
        )

        results = [
            self.engine.qualify(
                representation=candidate,
                evidence=profile.evidence,
                contradicted_evidence_keys=profile.contradicted_evidence_keys,
                # Contradictions here describe the whole evidence profile, so
                # per-representation "unused key" warnings would only be noise.
                report_unused_contradictions=False,
            )
            for candidate in candidates
        ]

        summary: dict[QualificationStatus, list[UncertaintyRepresentation]] = {
            status: [] for status in QualificationStatus
        }
        for result in results:
            summary[result.status].append(result.representation)

        return AssessmentResponse(
            evidence_keys=profile.evidence,
            contradicted_evidence_keys=profile.contradicted_evidence_keys,
            conflicts=profile.conflicts,
            limitations=profile.limitations,
            sources=profile.sources,
            results=results,
            summary=summary,
        )
