# ECUQ Project Delivery Tracker

## Purpose

This document tracks the development and delivery of the Evidence-Constrained Uncertainty Qualification (ECUQ) project. It records what has been implemented, where supporting evidence can be found, and what remains to be completed.

The tracker will be updated throughout development so that the repository, project board, technical documentation, testing evidence, deployment, and final demonstration remain aligned.

## Delivery Status

| Area | Current Evidence | Location | Status | Next Action |
|---|---|---|---|---|
| Source repository | Incremental commits across three sprints | Repository root | Complete | Share with `quantic-grader` |
| Development environment | Python 3.11; runtime and development dependencies separated | `requirements.txt`, `requirements-dev.txt` | Complete | None |
| Application foundation | FastAPI service with root and health endpoints | `app/main.py` | Complete | None |
| Core evidence model | Completeness, staleness and semantic inconsistency evidence | `app/models/evidence.py` | Complete | None |
| Assumption registry | Five representations with assumptions and validators | `app/services/assumption_registry.py`, `app/services/validators.py` | Complete | None |
| Qualification engine | Four outcomes with traceable assessments; generic decision rule | `app/services/qualification_engine.py` | Complete | None |
| Evidence adapter | Structured evidence connected to the engine; conflict detection | `app/services/evidence_adapter.py` | Complete | None |
| API | Discovery, qualification, assessment and scenario endpoints | `app/main.py` | Complete | None |
| User interface | Browser interface with scenarios, evidence map, next steps and report download | `app/static/index.html` | Complete | None |
| Reporting | Downloadable Markdown assessment report | `app/services/report.py` | Complete | None |
| Automated tests | 116 tests, 100% line and branch coverage | `tests/` | Complete | Keep extending with new features |
| Continuous integration | Ruff linting, tests and enforced coverage on every push | `.github/workflows/ci.yml` | Complete | None |
| Deployment | Live on Render free web service; deploys after CI passes | `render.yaml` | Complete | None |
| Project planning | Sprint structure and user stories | Task board, `docs/sprints/` | In Progress | Confirm all items are marked done and add board link to README |
| Sprint documentation | Sprints 1 to 3 recorded | `docs/sprints/` | Complete | Fill in sprint dates |
| Design and testing document | Architecture, patterns, deployment costs, testing | `docs/DESIGN_AND_TESTING.md` | Complete | None |
| README | Overview, links, setup, testing, CI/CD | `README.md` | In Progress | Replace link placeholders |
| Final demonstration | Script prepared | — | Not Started | Record 15 to 20 minute video |

## Current Development Baseline

- 116 automated tests passing, with 100% line and branch coverage.
- Lint clean (Ruff).
- All four qualification outcomes demonstrated by synthetic scenarios.
- All five uncertainty representations validated beyond key presence.

## Working Principle

Project status should reflect what has actually been implemented and verified. Planned functionality remains marked as not started or in progress until corresponding code, tests, or documentation exist.

Design decisions, test results, evaluation results, and deployment information will be recorded as they are produced rather than reconstructed at the end of the project.
