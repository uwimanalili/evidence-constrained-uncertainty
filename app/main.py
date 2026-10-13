
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.models.qualification import QualificationResult
from app.models.uncertainty import UncertaintyRepresentation
from app.services.qualification_engine import QualificationEngine


app = FastAPI(
    title="Evidence-Constrained Uncertainty Qualification",
    description=(
        "A software system for evaluating whether available data-quality "
        "evidence supports candidate uncertainty representations."
    ),
    version="0.2.0",
)

qualification_engine = QualificationEngine()


class QualificationRequest(BaseModel):
    """Input submitted to the ECUQ qualification service."""

    representation: UncertaintyRepresentation

    evidence: dict[str, Any] = Field(
        default_factory=dict,
        description="Available evidence and its associated values.",
    )

    contradicted_evidence_keys: set[str] = Field(
        default_factory=set,
        description="Evidence keys explicitly identified as contradicted.",
    )


@app.get("/")
def read_root() -> dict[str, str]:
    """Return basic information confirming that ECUQ is running."""
    return {
        "system": "ECUQ",
        "status": "running",
        "message": (
            "Evidence-Constrained Uncertainty Qualification "
            "service is available."
        ),
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    """Provide a lightweight application health check."""
    return {"status": "healthy"}


@app.post("/qualify", response_model=QualificationResult)
def qualify_evidence(
    request: QualificationRequest,
) -> QualificationResult:
    """Evaluate registered evidential obligations for a candidate.

    This initial version performs structural evidence checks.
    It does not independently establish statistical validity.
    """
    return qualification_engine.qualify(
        representation=request.representation,
        evidence=request.evidence,
        contradicted_evidence_keys=request.contradicted_evidence_keys,
    )
