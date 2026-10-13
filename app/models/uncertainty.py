from enum import Enum

from pydantic import BaseModel, Field


class UncertaintyRepresentation(str, Enum):
    """Candidate uncertainty representations considered by ECUQ."""

    GAUSSIAN = "gaussian"
    EMPIRICAL_DISTRIBUTION = "empirical_distribution"
    BOUNDED_INTERVAL = "bounded_interval"
    SEMANTIC_ALTERNATIVES = "semantic_alternatives"
    TEMPORAL_INTERVAL = "temporal_interval"


class AssumptionRequirement(BaseModel):
    """An evidential requirement that must be assessed before a
    candidate uncertainty representation can be justified.
    """

    key: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    required_evidence_keys: set[str] = Field(default_factory=set)


class RepresentationRequirements(BaseModel):
    """Assumptions associated with one candidate representation."""

    representation: UncertaintyRepresentation
    assumptions: list[AssumptionRequirement]
