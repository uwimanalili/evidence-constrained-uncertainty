# Sprint 2: Qualification core

**Dates:** REPLACE (start date) to REPLACE (end date)

## Sprint goal

Implement the core ECUQ qualification logic and make it available through
the API.

## User stories

- As a data analyst, I want to describe data-quality evidence in a structured
  way, so that it can be assessed consistently.
- As a data analyst, I want to know which assumptions each uncertainty
  representation depends on, so that I understand what evidence I need.
- As a data analyst, I want to submit evidence for a candidate representation
  and receive a qualification outcome with an explanation, so that I can
  decide whether to use it.

## Completed work

- Evidence model (`QualityEvidence`) for completeness, staleness and semantic
  inconsistency, with source and limitations.
- Uncertainty representation model and assumption requirements.
- Assumption registry for five representations.
- Qualification engine with four outcomes (admissible, conditional,
  unresolved, unjustified) and a traceable assessment per assumption.
- `POST /qualify` endpoint.
- Validation of interval bounds (finite numbers, lower ≤ upper).
- GitHub Actions CI running the test suite on every push.

## Verification

27 automated tests passing: model, registry, engine and API tests, including
regression tests for reversed, equal, missing and non-numeric bounds.

## Sprint review

The core workflow worked end to end for a single representation. Review
found that only bounded intervals had value validation; other representations
accepted invalid evidence (for example, a negative standard deviation). The
structured evidence model was also not yet connected to the engine. Both
were carried into Sprint 3.
