from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class EvidenceType(str, Enum):
    """Data-quality evidence categories currently supported by ECUQ."""

    COMPLETENESS = "completeness"
    STALENESS = "staleness"
    SEMANTIC_INCONSISTENCY = "semantic_inconsistency"


class EvidenceSource(BaseModel):
    """Describes where a piece of data-quality evidence originated."""

    system: str = Field(
        ...,
        min_length=1,
        description="System, dataset, monitor, or process that produced the evidence.",
    )
    reference: str | None = Field(
        default=None,
        description="Optional identifier or reference for traceability.",
    )


class QualityEvidence(BaseModel):
    """Structured evidence supplied to the ECUQ qualification process."""

    evidence_type: EvidenceType

    observed_value: float | str | bool | None = Field(
        default=None,
        description="Observed data-quality measurement or condition.",
    )

    context: dict[str, Any] = Field(
        default_factory=dict,
        description="Context required to interpret the evidence.",
    )

    supporting_observations: list[str] = Field(
        default_factory=list,
        description=(
            "Additional observations supporting interpretation of the evidence."
        ),
    )

    source: EvidenceSource

    limitations: list[str] = Field(
        default_factory=list,
        description="Known limitations of the available evidence.",
    )

    contradicts: list[str] = Field(
        default_factory=list,
        description=(
            "Evidence keys that this evidence explicitly contradicts "
            "(for example, a normality test that rejected 'distributional_form')."
        ),
    )
