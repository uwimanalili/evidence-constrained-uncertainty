from app.models.uncertainty import (
    AssumptionRequirement,
    RepresentationRequirements,
    UncertaintyRepresentation,
)
from app.services.validators import (
    EvidenceValidator,
    validate_bounds,
    validate_comparable_history,
    validate_distributional_form,
    validate_gaussian_parameters,
    validate_semantic_alternatives,
    validate_temporal_dynamics,
)


class AssumptionRegistry:
    """Provides explicit evidential requirements for supported
    uncertainty representations.

    The registry does not decide whether a representation is admissible.
    It exposes the assumptions that the qualification engine must assess
    and, for each assumption, the validator that checks whether the
    supplied evidence is internally valid (Registry + Strategy patterns).

    Adding a new representation means adding one entry here; the
    qualification engine does not change.
    """

    def __init__(self) -> None:
        self._requirements = self._build_default_registry()
        self._validators = self._build_default_validators()

    def get(
        self,
        representation: UncertaintyRepresentation,
    ) -> RepresentationRequirements:
        return self._requirements[representation]

    def supported_representations(
        self,
    ) -> list[UncertaintyRepresentation]:
        return list(self._requirements.keys())

    def validator_for(
        self,
        representation: UncertaintyRepresentation,
        assumption_key: str,
    ) -> EvidenceValidator | None:
        """Return the validator for one assumption, if one is registered."""
        return self._validators.get((representation, assumption_key))

    @staticmethod
    def _build_default_validators() -> dict[
        tuple[UncertaintyRepresentation, str],
        EvidenceValidator,
    ]:
        rep = UncertaintyRepresentation
        return {
            (rep.GAUSSIAN, "distributional_form"): validate_distributional_form,
            (rep.GAUSSIAN, "parameter_estimation"): validate_gaussian_parameters,
            (rep.EMPIRICAL_DISTRIBUTION, "comparable_history"): (
                validate_comparable_history
            ),
            (rep.BOUNDED_INTERVAL, "defensible_bounds"): validate_bounds,
            (rep.SEMANTIC_ALTERNATIVES, "known_alternatives"): (
                validate_semantic_alternatives
            ),
            (rep.TEMPORAL_INTERVAL, "temporal_dynamics"): (
                validate_temporal_dynamics
            ),
        }

    @staticmethod
    def _build_default_registry() -> dict[
        UncertaintyRepresentation,
        RepresentationRequirements,
    ]:
        return {
            UncertaintyRepresentation.GAUSSIAN: RepresentationRequirements(
                representation=UncertaintyRepresentation.GAUSSIAN,
                assumptions=[
                    AssumptionRequirement(
                        key="distributional_form",
                        description=(
                            "Evidence supports using a Gaussian "
                            "distributional form."
                        ),
                        required_evidence_keys={"distributional_form"},
                    ),
                    AssumptionRequirement(
                        key="parameter_estimation",
                        description=(
                            "Evidence is available to estimate the "
                            "required distribution parameters."
                        ),
                        required_evidence_keys={
                            "estimated_mean",
                            "estimated_standard_deviation",
                        },
                    ),
                ],
            ),
            UncertaintyRepresentation.EMPIRICAL_DISTRIBUTION:
                RepresentationRequirements(
                    representation=(
                        UncertaintyRepresentation.EMPIRICAL_DISTRIBUTION
                    ),
                    assumptions=[
                        AssumptionRequirement(
                            key="comparable_history",
                            description=(
                                "Sufficient comparable historical "
                                "observations are available."
                            ),
                            required_evidence_keys={
                                "historical_observations",
                                "comparability_basis",
                            },
                        ),
                    ],
                ),
            UncertaintyRepresentation.BOUNDED_INTERVAL:
                RepresentationRequirements(
                    representation=UncertaintyRepresentation.BOUNDED_INTERVAL,
                    assumptions=[
                        AssumptionRequirement(
                            key="defensible_bounds",
                            description=(
                                "Evidence supports defensible lower "
                                "and upper constraints."
                            ),
                            required_evidence_keys={
                                "lower_bound",
                                "upper_bound",
                            },
                        ),
                    ],
                ),
            UncertaintyRepresentation.SEMANTIC_ALTERNATIVES:
                RepresentationRequirements(
                    representation=(
                        UncertaintyRepresentation.SEMANTIC_ALTERNATIVES
                    ),
                    assumptions=[
                        AssumptionRequirement(
                            key="known_alternatives",
                            description=(
                                "The competing semantic definitions "
                                "or interpretations are explicitly known."
                            ),
                            required_evidence_keys={
                                "definition_a",
                                "definition_b",
                            },
                        ),
                    ],
                ),
            UncertaintyRepresentation.TEMPORAL_INTERVAL:
                RepresentationRequirements(
                    representation=UncertaintyRepresentation.TEMPORAL_INTERVAL,
                    assumptions=[
                        AssumptionRequirement(
                            key="temporal_dynamics",
                            description=(
                                "Evidence supports assumptions about "
                                "how the value may change over time."
                            ),
                            required_evidence_keys={
                                "age",
                                "change_rate_bound",
                            },
                        ),
                    ],
                ),
        }
