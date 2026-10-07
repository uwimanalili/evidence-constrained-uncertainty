# ECUQ Project Delivery Tracker

## Purpose

This document tracks the development and delivery of the Evidence-Constrained Uncertainty Qualification (ECUQ) project. It records what has been implemented, where supporting evidence can be found, and what remains to be completed.

The tracker will be updated throughout development so that the repository, project board, technical documentation, testing evidence, deployment, and final demonstration remain aligned.

## Delivery Status

| Area | Current Evidence | Location | Status | Next Action |
|---|---|---|---|---|
| Source repository | GitHub repository established with incremental commits | Repository root | In Progress | Continue committing tested development increments |
| Development environment | Python 3.11 environment and project dependencies established | `requirements.txt` | Complete | Maintain dependencies as implementation evolves |
| Application foundation | FastAPI service with root and health endpoints | `app/main.py` | Complete | Begin core ECUQ functionality |
| Automated tests | Root and health endpoint tests implemented and passing | `tests/test_main.py` | In Progress | Expand tests alongside each new feature |
| Project planning | GitHub Project established with sprint structure | GitHub Project | In Progress | Keep tasks and sprint status aligned with actual work |
| Sprint documentation | Documentation location established | `docs/sprints/` | In Progress | Record sprint goals, completed work, review results and remaining work |
| System architecture | Initial ECUQ architecture defined conceptually | `docs/architecture/` | In Progress | Document components and design decisions as they are implemented |
| Core evidence model | Requirements identified | `app/` | Not Started | Implement structured representation of data-quality evidence |
| Assumption registry | Concept defined | `app/` | Not Started | Define assumptions required by supported uncertainty representations |
| Qualification engine | Four qualification outcomes defined | `app/` | Not Started | Implement admissibility evaluation and reasoning trace |
| Testing strategy | Initial API tests established | `tests/`, `docs/testing/` | In Progress | Add unit, integration, edge-case and failure-path testing |
| Continuous integration | Not implemented yet | `.github/workflows/` | Not Started | Configure automated checks for repository changes |
| Evaluation | Evaluation area established | `docs/evaluation/` | Not Started | Define scenarios, metrics and reproducible experiments |
| Deployment | Application currently runs locally | — | Not Started | Select and configure deployment approach |
| Technical documentation | Documentation structure established | `docs/` | In Progress | Document architecture, testing, deployment and key design decisions |
| README | Initial project description available | `README.md` | In Progress | Add setup, usage, testing, architecture and project links |
| Final demonstration | Not prepared yet | — | Not Started | Prepare demonstration after the implementation is stable |

## Current Development Baseline

The following functionality has been implemented and verified:

- ECUQ repository and local development environment established.
- Python 3.11.6 is being used for development.
- FastAPI application initialized.
- Root endpoint implemented.
- Health-check endpoint implemented.
- Interactive API documentation available when the application is running locally.
- Automated testing configured with pytest.
- Root endpoint test passes.
- Health endpoint test passes.
- Latest verified test run: 2 tests passed.
- Implemented application and testing changes have been committed and pushed to GitHub.

## Planned Core Workflow

The intended ECUQ workflow is:

Data-quality evidence  
→ evidence model  
→ candidate uncertainty representation  
→ required assumptions  
→ qualification decision  
→ traceable explanation

The qualification decision will distinguish between:

- `ADMISSIBLE`
- `CONDITIONAL`
- `UNRESOLVED`
- `UNJUSTIFIED`

The implementation will initially focus on three different forms of data-quality evidence:

1. Completeness
2. Staleness
3. Semantic inconsistency

These cases were selected because they represent different uncertainty problems rather than variations of the same defect.

## Working Principle

Project status should reflect what has actually been implemented and verified. Planned functionality remains marked as not started or in progress until corresponding code, tests, or documentation exist.

Design decisions, test results, evaluation results, and deployment information will be recorded as they are produced rather than reconstructed at the end of the project.