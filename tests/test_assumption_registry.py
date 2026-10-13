import pytest

from app.models.uncertainty import UncertaintyRepresentation
from app.services.assumption_registry import AssumptionRegistry


@pytest.fixture
def registry() -> AssumptionRegistry:
    return AssumptionRegistry()


def test_registry_supports_five_representations(
    registry: AssumptionRegistry,
) -> None:
    supported = registry.supported_representations()

    assert len(supported) == 5
    assert UncertaintyRepresentation.GAUSSIAN in supported
    assert UncertaintyRepresentation.BOUNDED_INTERVAL in supported
    assert UncertaintyRepresentation.SEMANTIC_ALTERNATIVES in supported


def test_gaussian_requires_distribution_and_parameters(
    registry: AssumptionRegistry,
) -> None:
    requirements = registry.get(UncertaintyRepresentation.GAUSSIAN)

    assumption_keys = {
        assumption.key for assumption in requirements.assumptions
    }

    assert "distributional_form" in assumption_keys
    assert "parameter_estimation" in assumption_keys


def test_bounded_interval_requires_explicit_bounds(
    registry: AssumptionRegistry,
) -> None:
    requirements = registry.get(
        UncertaintyRepresentation.BOUNDED_INTERVAL
    )

    required_keys = set().union(
        *[
            assumption.required_evidence_keys
            for assumption in requirements.assumptions
        ]
    )

    assert required_keys == {"lower_bound", "upper_bound"}


def test_semantic_alternatives_require_known_definitions(
    registry: AssumptionRegistry,
) -> None:
    requirements = registry.get(
        UncertaintyRepresentation.SEMANTIC_ALTERNATIVES
    )

    required_keys = set().union(
        *[
            assumption.required_evidence_keys
            for assumption in requirements.assumptions
        ]
    )

    assert required_keys == {"definition_a", "definition_b"}
