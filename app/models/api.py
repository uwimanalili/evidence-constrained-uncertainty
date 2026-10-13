"""Request and response models for the ECUQ HTTP API."""

from typing import Any

from pydantic import BaseModel, Field

from app.models.evidence import QualityEvidence
from app.models.qualification import QualificationResult, QualificationStatus
from app.models.uncertainty import UncertaintyRepresentation


class QualificationRequest(BaseModel):
    """Evaluate one candidate representation against raw evidence keys."""

    representation: UncertaintyRepresentation

    evidence: dict[str, Any] = Field(
        default_factory=dict,
        description="Available evidence and its associated values.",
    )

    contradicted_evidence_keys: set[str] = Field(
        default_factory=set,
        description="Evidence keys explicitly identified as contradicted.",
    )


class AssessmentRequest(BaseModel):
    """Evaluate candidate representations against structured evidence."""

    evidence: list[QualityEvidence] = Field(
        ...,
        min_length=1,
        description="Structured data-quality evidence records.",
    )

    representations: list[UncertaintyRepresentation] | None = Field(
        default=None,
        description="Candidates to evaluate. Omit to evaluate all.",
    )


class AssessmentResponse(BaseModel):
    """Outcome of evaluating every candidate against the same evidence."""

    evidence_keys: dict[str, Any]
    contradicted_evidence_keys: set[str]
    conflicts: list[str]
    limitations: list[str]
    sources: list[str]
    results: list[QualificationResult]
    summary: dict[QualificationStatus, list[UncertaintyRepresentation]]


class Scenario(BaseModel):
    """A ready-made synthetic example used for demonstration."""

    id: str
    title: str
    description: str
    request: AssessmentRequest
