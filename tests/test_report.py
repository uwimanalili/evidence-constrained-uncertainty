"""Tests for the Markdown assessment report."""

from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.main import app, assessment_service
from app.models.api import AssessmentRequest
from app.scenarios import get_scenario
from app.services.report import _cell, render_markdown

client = TestClient(app)
FIXED_TIME = datetime(2026, 10, 14, 9, 30, tzinfo=UTC)


def assess_scenario(scenario_id: str):
    scenario = get_scenario(scenario_id)
    assert scenario is not None
    return assessment_service.assess(scenario.request)


def test_report_contains_summary_results_and_timestamp() -> None:
    report = render_markdown(assess_scenario("completeness"), FIXED_TIME)

    assert report.startswith("# ECUQ assessment report")
    assert "Generated: 2026-10-14 09:30 UTC" in report
    assert "| Admissible | bounded interval |" in report
    assert "| Conditional | gaussian |" in report
    assert "### gaussian: Conditional" in report
    assert "Provide evidence for distributional form" in report


def test_report_includes_conflicts_and_limitations() -> None:
    report = render_markdown(assess_scenario("conflict"), FIXED_TIME)

    assert "### Conflicts and contradictions" in report
    assert "Conflicting values for 'age'" in report
    assert "Contradicted evidence keys: age, distributional_form" in report
    assert "### Stated limitations" in report


def test_report_without_conflicts_omits_that_section() -> None:
    report = render_markdown(assess_scenario("semantic"), FIXED_TIME)

    assert "Conflicts and contradictions" not in report


def test_report_handles_no_evidence_keys() -> None:
    request = AssessmentRequest.model_validate(
        {"evidence": [{"evidence_type": "staleness", "source": {"system": "x"}}]}
    )
    report = render_markdown(assessment_service.assess(request), FIXED_TIME)

    assert "No evidence keys were derived." in report
    assert "| Admissible | None |" in report


def test_table_cells_are_escaped() -> None:
    assert _cell("a|b\nc") == "a\\|b c"


def test_report_endpoint_returns_downloadable_markdown() -> None:
    scenario = client.get("/scenarios/staleness").json()
    response = client.post("/assess/report", json=scenario["request"])

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    assert "ecuq-assessment-report.md" in response.headers["content-disposition"]
    assert "### temporal interval: Admissible" in response.text


def test_report_endpoint_rejects_invalid_request() -> None:
    assert client.post("/assess/report", json={"evidence": []}).status_code == 422
