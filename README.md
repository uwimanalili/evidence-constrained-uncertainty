# ECUQ: Evidence-Constrained Uncertainty Qualification

## Why this matters

In health information systems, a monthly figure is often published before every facility has reported, and it can change weeks later. Dashboards rarely say whether the data behind a number can support the confidence shown with it. ECUQ asks that question first: given the evidence on completeness, timeliness and consistency, which ways of expressing uncertainty are actually justified?

This project is the starting point for my planned PhD research on evidence-based confidence for decisions in low-resource health systems.

## What ECUQ does

ECUQ is a web service that decides which uncertainty representations
(Gaussian, empirical distribution, bounded interval, semantic alternatives,
temporal interval) are justified by the data-quality evidence actually
available, and explains why.

Instead of assuming an uncertainty model and hoping the data fit it, ECUQ
checks every assumption a representation relies on against the evidence
(completeness, staleness, semantic inconsistency) and returns one of four
outcomes, with a full assumption-by-assumption trace:

| Outcome | Meaning |
|---|---|
| **admissible** | Every assumption is supported by present, valid evidence. |
| **conditional** | Some assumptions are supported; others lack evidence. |
| **unresolved** | Not enough evidence to justify or reject. |
| **unjustified** | An assumption is contradicted, or its evidence is invalid. |

## Project links

| | |
|---|---|
| Live application | **https://ecuq.onrender.com/ui** |
| Interactive API docs | **https://ecuq.onrender.com/docs** |
| Agile task board | **https://github.com/users/uwimanalili/projects/1** (private; I have granted access to quantic-grader only) |
| Design and testing document | [docs/DESIGN_AND_TESTING.md](docs/DESIGN_AND_TESTING.md) |
| Sprint records | [docs/sprints/](docs/sprints/) |
| Delivery tracker | [docs/PROJECT_DELIVERY_TRACKER.md](docs/PROJECT_DELIVERY_TRACKER.md) |

> The live application runs on Render's free tier and sleeps when idle.
> The first request after a pause can take about a minute.

## Features

- Qualifies five uncertainty representations against structured evidence.
- Validates evidence, not just its presence (for example, a negative standard
  deviation or reversed interval bounds make a representation unjustified).
- Detects conflicting evidence from different sources and reports it instead
  of silently picking a value.
- Explains every decision with a traceable assessment of each assumption.
- Recommends next steps: for every representation that is not admissible, states
  exactly which evidence to provide, resolve, or correct.
- Evidence map: a visual grid showing each assumption's support at a glance.
- Downloadable Markdown assessment report for audit trails and sharing.
- Browser interface with four synthetic scenarios, plus full REST API.

## Architecture

Layered FastAPI service: API → evidence adapter → qualification engine →
assumption registry with per-assumption validators (Registry and Strategy
patterns). See [docs/DESIGN_AND_TESTING.md](docs/DESIGN_AND_TESTING.md) for the
full design, patterns, deployment options, and testing.

```
app/
  main.py                  HTTP endpoints (thin)
  scenarios.py             Synthetic demonstration scenarios
  models/                  Pydantic domain and API models
  services/
    assessment_service.py  Assess all representations from evidence records
    evidence_adapter.py    QualityEvidence records -> evidence profile
    report.py              Markdown assessment report
    qualification_engine.py  Generic decision rule
    assumption_registry.py   Assumptions and validators per representation
    validators.py          Evidence validity checks
  static/index.html        Browser interface
tests/                     116 automated tests (100% coverage)
```

## API overview

| Method | Path | Purpose |
|---|---|---|
| GET | `/representations` | Representations and the evidence each requires |
| GET | `/representations/{name}` | Requirements for one representation |
| POST | `/qualify` | Qualify one representation against evidence keys |
| POST | `/assess` | Qualify all representations against evidence records |
| POST | `/assess/report` | Download the assessment as a Markdown report |
| GET | `/scenarios` | Synthetic demonstration scenarios |
| GET | `/ui` | Browser interface |
| GET | `/health` | Health check |

Example:

```bash
curl -X POST http://127.0.0.1:8000/qualify \
  -H "Content-Type: application/json" \
  -d '{"representation": "bounded_interval",
       "evidence": {"lower_bound": 1840, "upper_bound": 2600}}'
```

## Running locally

Requires Python 3.11 or later.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/ui or http://127.0.0.1:8000/docs.

## Testing

```bash
ruff check app tests
python -m pytest -v --cov --cov-report=term-missing
```

## CI/CD

- **CI:** GitHub Actions runs linting and the full test suite with coverage on
  every push and pull request to `main`. Coverage below 95% fails the build.
- **CD:** Render deploys from `render.yaml` and only deploys commits on `main`
  whose CI checks have passed.
  
## Team and roles

This is an individual capstone project. I, Liliane Uwimana, held every Scrum role:
Product Owner (user stories and priorities), Scrum Master (sprint planning and
the task board), developer, and Code Owner (reviewing and approving all changes
to `main`).

## Project management

Developed with Scrum over three sprints. Sprint goals, completed work and
reviews are recorded in [docs/sprints/](docs/sprints/), and tasks and user stories
are tracked on the task board linked above.

## Data

All scenarios use synthetic data. No real or personal data is included.
