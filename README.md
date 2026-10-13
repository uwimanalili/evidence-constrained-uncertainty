# ECUQ: Evidence-Constrained Uncertainty Qualification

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
| **unjustified** | An assumption is contradicted or its evidence is invalid. |

## Project links

| | |
|---|---|
| Live application | **https://REPLACE-WITH-RENDER-URL.onrender.com/ui** |
| Interactive API docs | **https://REPLACE-WITH-RENDER-URL.onrender.com/docs** |
| Agile task board | **REPLACE-WITH-GITHUB-PROJECT-OR-TRELLO-LINK** |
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
- Browser interface with four synthetic scenarios, plus full REST API.

## Architecture

Layered FastAPI service: API → evidence adapter → qualification engine →
assumption registry with per-assumption validators (Registry and Strategy
patterns). See [docs/DESIGN_AND_TESTING.md](docs/DESIGN_AND_TESTING.md) for the
full design, patterns, deployment options and testing.

```
app/
  main.py                  HTTP endpoints (thin)
  scenarios.py             Synthetic demonstration scenarios
  models/                  Pydantic domain and API models
  services/
    evidence_adapter.py    QualityEvidence records -> evidence profile
    qualification_engine.py  Generic decision rule
    assumption_registry.py   Assumptions and validators per representation
    validators.py          Evidence validity checks
  static/index.html        Browser interface
tests/                     103 automated tests (100% coverage)
```

## API overview

| Method | Path | Purpose |
|---|---|---|
| GET | `/representations` | Representations and the evidence each requires |
| GET | `/representations/{name}` | Requirements for one representation |
| POST | `/qualify` | Qualify one representation against evidence keys |
| POST | `/assess` | Qualify all representations against evidence records |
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

## Project management

Developed with Scrum over three sprints. Sprint goals, completed work and
reviews are recorded in [docs/sprints/](docs/sprints/), and tasks and user stories
are tracked on the task board linked above.

## Data

All scenarios use synthetic data. No real or personal data is included.
