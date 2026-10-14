"""API tests for discovery, structured assessment, scenarios and the UI."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

EVERY_REPRESENTATION = {
    "gaussian",
    "empirical_distribution",
    "bounded_interval",
    "semantic_alternatives",
    "temporal_interval",
}


def test_list_representations() -> None:
    response = client.get("/representations")

    assert response.status_code == 200
    names = {item["representation"] for item in response.json()}
    assert names == EVERY_REPRESENTATION


def test_get_one_representation() -> None:
    response = client.get("/representations/bounded_interval")

    assert response.status_code == 200
    keys = response.json()["assumptions"][0]["required_evidence_keys"]
    assert set(keys) == {"lower_bound", "upper_bound"}


def test_unknown_representation_is_rejected() -> None:
    assert client.get("/representations/unknown").status_code == 422


def test_scenarios_are_listed() -> None:
    response = client.get("/scenarios")

    assert response.status_code == 200
    ids = [scenario["id"] for scenario in response.json()]
    assert ids == ["completeness", "staleness", "semantic", "conflict"]


def test_missing_scenario_returns_404() -> None:
    assert client.get("/scenarios/does-not-exist").status_code == 404


@pytest.mark.parametrize(
    ("scenario_id", "expected"),
    [
        (
            "completeness",
            {"bounded_interval": "admissible", "gaussian": "conditional"},
        ),
        ("staleness", {"temporal_interval": "admissible"}),
        ("semantic", {"semantic_alternatives": "admissible"}),
        (
            "conflict",
            {"temporal_interval": "unjustified", "gaussian": "unjustified"},
        ),
    ],
)
def test_scenario_assessment_outcomes(
    scenario_id: str, expected: dict[str, str]
) -> None:
    scenario = client.get(f"/scenarios/{scenario_id}").json()
    response = client.post("/assess", json=scenario["request"])

    assert response.status_code == 200
    statuses = {r["representation"]: r["status"] for r in response.json()["results"]}
    assert set(statuses) == EVERY_REPRESENTATION
    for representation, status in expected.items():
        assert statuses[representation] == status


def test_assess_reports_conflicts_and_summary() -> None:
    scenario = client.get("/scenarios/conflict").json()
    body = client.post("/assess", json=scenario["request"]).json()

    assert "age" in body["contradicted_evidence_keys"]
    assert len(body["conflicts"]) == 1
    assert set(body["summary"]["unjustified"]) == {"gaussian", "temporal_interval"}
    assert all(result["warnings"] == [] for result in body["results"])


def test_assess_results_include_next_steps() -> None:
    scenario = client.get("/scenarios/completeness").json()
    body = client.post("/assess", json=scenario["request"]).json()
    steps = {r["representation"]: r["next_steps"] for r in body["results"]}

    assert steps["bounded_interval"] == []
    assert steps["gaussian"] == [
        "Provide evidence for distributional form: distributional_form."
    ]


def test_assess_subset_of_representations() -> None:
    response = client.post(
        "/assess",
        json={
            "evidence": [
                {
                    "evidence_type": "staleness",
                    "observed_value": 3,
                    "context": {"change_rate_bound": 0.5},
                    "source": {"system": "test"},
                }
            ],
            "representations": ["temporal_interval"],
        },
    )

    assert response.status_code == 200
    results = response.json()["results"]
    assert len(results) == 1
    assert results[0]["status"] == "admissible"


@pytest.mark.parametrize(
    "body",
    [
        {"evidence": []},
        {},
        {"evidence": [{"evidence_type": "noise", "source": {"system": "x"}}]},
        {"evidence": [{"evidence_type": "staleness", "source": {"system": ""}}]},
    ],
)
def test_invalid_assessment_requests_are_rejected(body: dict) -> None:
    assert client.post("/assess", json=body).status_code == 422


def test_user_interface_is_served() -> None:
    response = client.get("/ui")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Assess evidence" in response.text
    assert "Download report" in response.text
    assert "Evidence map" in response.text
