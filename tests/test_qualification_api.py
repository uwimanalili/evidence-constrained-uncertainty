from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_qualify_admissible_bounds() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {
                "lower_bound": 0,
                "upper_bound": 100,
            },
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "admissible"
    assert result["representation"] == "bounded_interval"
    assert len(result["assessments"]) == 1


def test_qualify_unresolved_without_evidence() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {},
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "unresolved"


def test_qualify_conditional_gaussian() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "gaussian",
            "evidence": {
                "distributional_form": "gaussian",
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "conditional"


def test_qualify_unjustified_contradiction() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "gaussian",
            "evidence": {
                "distributional_form": "gaussian",
                "estimated_mean": 10,
                "estimated_standard_deviation": 2,
            },
            "contradicted_evidence_keys": [
                "distributional_form"
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "unjustified"


def test_invalid_representation_rejected() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "unsupported_model",
            "evidence": {},
        },
    )

    assert response.status_code == 422


def test_missing_representation_rejected() -> None:
    response = client.post(
        "/qualify",
        json={
            "evidence": {
                "lower_bound": 0,
                "upper_bound": 100,
            },
        },
    )

    assert response.status_code == 422


def test_result_includes_assumption_trace() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {
                "lower_bound": 0,
            },
        },
    )

    assert response.status_code == 200

    result = response.json()
    assessment = result["assessments"][0]

    assert "upper_bound" in assessment["missing_evidence_keys"]
    assert "lower_bound" in assessment["available_evidence_keys"]
    assert assessment["support"] == "unknown"

# --- Regression tests for interval validation ---------------------------

def test_reversed_bounds_are_unjustified() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {
                "lower_bound": 100,
                "upper_bound": 20,
            },
            "contradicted_evidence_keys": [],
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "unjustified"
    assert result["assessments"][0]["support"] == "unsupported"


def test_equal_bounds_are_admissible() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {
                "lower_bound": 50,
                "upper_bound": 50,
            },
            "contradicted_evidence_keys": [],
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "admissible"


def test_missing_upper_bound_is_not_admissible() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {
                "lower_bound": 10,
            },
            "contradicted_evidence_keys": [],
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] != "admissible"


def test_nonnumeric_bounds_are_not_admissible() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {
                "lower_bound": "unknown",
                "upper_bound": 100,
            },
            "contradicted_evidence_keys": [],
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "unjustified"
    assert "finite number" in result["assessments"][0]["explanation"]


def test_unused_contradicted_key_produces_warning() -> None:
    response = client.post(
        "/qualify",
        json={
            "representation": "bounded_interval",
            "evidence": {"lower_bound": 0, "upper_bound": 1},
            "contradicted_evidence_keys": ["typo_key"],
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "admissible"
    assert "typo_key" in result["warnings"][0]
