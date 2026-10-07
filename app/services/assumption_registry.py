from app.models.uncertainty import (
    AssumptionRequirement,
    RepresentationRequirements,
    UncertaintyRepresentation,
)


class AssumptionRegistry:
    """Provides explicit evidential requirements for supported
    uncertainty representations.

    The registry does not decide whether a representation is admissible.
    It exposes the assumptions that the qualification engine must assess.
    """

    def __init__(self) -> None:
        self._requirements = self._build_default_registry()

    def get(
        self,
        representation: UncertaintyRepresentation,
    ) -> RepresentationRequirements:
        return self._requirements[representation]

    def supported_representations(
        self,
    ) -> list[UncertaintyRepresentation]:
        return list(self._requirements.keys())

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