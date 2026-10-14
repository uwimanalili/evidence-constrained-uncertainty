# Sprint 3: Evidence validation, usability and delivery

**Dates:** REPLACE (start date) to REPLACE (end date)

## Sprint goal

Make every qualification decision depend on valid evidence, connect the
structured evidence model end to end, and deliver a deployed, documented
system.

## User stories

- As a data analyst, I want invalid evidence (such as a negative standard
  deviation) to be rejected as justification, so that the system never
  approves a representation the evidence undermines.
- As a data analyst, I want to submit my evidence records once and see which
  of all the representations are justified, so that I can compare options.
- As a data analyst, I want conflicting evidence from different sources to be
  flagged, so that disagreement is not hidden.
- As a new user, I want to discover which evidence each representation needs,
  so that I can prepare the right inputs.
- As a non-technical user, I want a simple browser interface with examples,
  so that I can use ECUQ without writing API requests.
- As a data analyst, I want to be told what evidence would make a
  representation admissible, so that I know what to collect next.
- As a data steward, I want to download an assessment report, so that I can
  keep an audit trail and share decisions.
- As the product owner, I want the system deployed automatically after tests
  pass, so that the live version is always a tested version.

## Completed work

- Per-assumption validators for all five representations (Strategy pattern);
  the engine no longer contains representation-specific code.
- Empty strings and empty lists treated as missing evidence.
- Warnings for contradicted keys that a representation does not use.
- Evidence adapter connecting `QualityEvidence` records to the engine, with
  conflict detection.
- New endpoints: `GET /representations`, `GET /representations/{name}`,
  `POST /assess`, `GET /scenarios`, `GET /scenarios/{id}`, `GET /ui`.
- Four synthetic demonstration scenarios covering every outcome.
- Browser interface (responsive, dark-mode aware) with an evidence map,
  verdict cards and a requirements reference panel.
- Next-step recommendations for every representation that is not admissible.
- Downloadable Markdown assessment report (`POST /assess/report`), built on a
  shared assessment service.
- CI extended with Ruff linting and enforced coverage (95% minimum).
- Runtime and development dependencies separated.
- Render deployment as code (`render.yaml`) with deploy-after-checks-pass.
- Design and testing document, README, and sprint records.

## Verification

116 automated tests passing, 100% line and branch coverage, lint clean.
Manual checks in `/docs` and `/ui` on desktop and mobile widths.

## Sprint review

All planned stories were delivered. Remaining ideas (statistical validators,
configurable registry, persistence) are recorded as future work in the
design document.
