"""HTTP entry point for ECUQ.

This module is intentionally thin: it validates requests, delegates to
the services layer and returns results. All qualification logic lives in
``app.services``.
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response

from app.models.api import (
    AssessmentRequest,
    AssessmentResponse,
    QualificationRequest,
    Scenario,
)
from app.models.qualification import QualificationResult
from app.models.uncertainty import (
    RepresentationRequirements,
    UncertaintyRepresentation,
)
from app.scenarios import SCENARIOS, get_scenario
from app.services.assessment_service import AssessmentService
from app.services.assumption_registry import AssumptionRegistry
from app.services.qualification_engine import QualificationEngine
from app.services.report import render_markdown

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="Evidence-Constrained Uncertainty Qualification",
    description=(
        "A software system for evaluating whether available data-quality "
        "evidence supports candidate uncertainty representations."
    ),
    version="1.0.0",
)

registry = AssumptionRegistry()
qualification_engine = QualificationEngine(registry)
assessment_service = AssessmentService(registry, qualification_engine)


@app.get("/", tags=["service"])
def read_root() -> dict[str, str]:
    """Return basic information confirming that ECUQ is running."""
    return {
        "system": "ECUQ",
        "status": "running",
        "message": (
            "Evidence-Constrained Uncertainty Qualification "
            "service is available."
        ),
        "interface": "/ui",
        "documentation": "/docs",
    }


@app.get("/health", tags=["service"])
def health_check() -> dict[str, str]:
    """Provide a lightweight application health check."""
    return {"status": "healthy"}


@app.get(
    "/representations",
    response_model=list[RepresentationRequirements],
    tags=["representations"],
)
def list_representations() -> list[RepresentationRequirements]:
    """List every supported representation and the evidence it requires."""
    return [registry.get(rep) for rep in registry.supported_representations()]


@app.get(
    "/representations/{representation}",
    response_model=RepresentationRequirements,
    tags=["representations"],
)
def get_representation(
    representation: UncertaintyRepresentation,
) -> RepresentationRequirements:
    """Show the assumptions and evidence keys for one representation."""
    return registry.get(representation)


@app.post(
    "/qualify",
    response_model=QualificationResult,
    tags=["qualification"],
)
def qualify_evidence(request: QualificationRequest) -> QualificationResult:
    """Evaluate one candidate representation against raw evidence keys.

    Checks are structural (presence, type, range and consistency of the
    evidence). They do not independently establish statistical validity.
    """
    return qualification_engine.qualify(
        representation=request.representation,
        evidence=request.evidence,
        contradicted_evidence_keys=request.contradicted_evidence_keys,
    )


@app.post(
    "/assess",
    response_model=AssessmentResponse,
    tags=["qualification"],
)
def assess_evidence(request: AssessmentRequest) -> AssessmentResponse:
    """Evaluate candidate representations against structured evidence.

    Evidence records are first combined into one evidence profile
    (conflicting values become contradictions), then every requested
    representation is qualified against that profile.
    """
    return assessment_service.assess(request)


@app.post(
    "/assess/report",
    tags=["qualification"],
    response_class=Response,
    responses={200: {"content": {"text/markdown": {}}}},
)
def assessment_report(request: AssessmentRequest) -> Response:
    """Return the assessment as a downloadable Markdown report."""
    report = render_markdown(assessment_service.assess(request))
    return Response(
        content=report,
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": (
                'attachment; filename="ecuq-assessment-report.md"'
            )
        },
    )


@app.get("/scenarios", response_model=list[Scenario], tags=["scenarios"])
def list_scenarios() -> list[Scenario]:
    """List the built-in synthetic demonstration scenarios."""
    return SCENARIOS


@app.get(
    "/scenarios/{scenario_id}",
    response_model=Scenario,
    tags=["scenarios"],
)
def read_scenario(scenario_id: str) -> Scenario:
    """Return one synthetic demonstration scenario."""
    scenario = get_scenario(scenario_id)
    if scenario is None:
        raise HTTPException(status_code=404, detail="Scenario not found.")
    return scenario


@app.get("/ui", include_in_schema=False)
def user_interface() -> FileResponse:
    """Serve the browser interface for interactive assessment."""
    return FileResponse(STATIC_DIR / "index.html")
