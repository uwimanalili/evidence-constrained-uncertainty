from enum import Enum

from pydantic import BaseModel, Field

from app.models.uncertainty import UncertaintyRepresentation


class EvidenceSupport(str, Enum):
    """Support state for an evidential obligation."""

    SUPPORTED = "supported"
    UNSUPPORTED = "unsupported"
    UNKNOWN = "unknown"


class QualificationStatus(str, Enum):
    """Overall ECUQ qualification outcome."""

    ADMISSIBLE = "admissible"
    CONDITIONAL = "conditional"
    UNRESOLVED = "unresolved"
    UNJUSTIFIED = "unjustified"


class AssumptionAssessment(BaseModel):
    """Assessment of one assumption required by a representation."""

    assumption_key: str
    support: EvidenceSupport
    required_evidence_keys: set[str] = Field(default_factory=set)
    available_evidence_keys: set[str] = Field(default_factory=set)
    missing_evidence_keys: set[str] = Field(default_factory=set)
    contradicted_evidence_keys: set[str] = Field(default_factory=set)
    explanation: str


class QualificationResult(BaseModel):
    """Traceable result returned by the ECUQ qualification engine."""

    representation: UncertaintyRepresentation
    status: QualificationStatus
    assessments: list[AssumptionAssessment]
    explanation: str
    next_steps: list[str] = Field(
        default_factory=list,
        description=(
            "Actions that would move this representation towards "
            "admissibility, derived from the assessment trace."
        ),
    )
    warnings: list[str] = Field(
        default_factory=list,
        description=(
            "Non-blocking notices, such as contradicted evidence keys "
            "that this representation does not use."
        ),
    )
