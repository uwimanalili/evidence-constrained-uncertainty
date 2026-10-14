# ECUQ Design and Testing Document

Evidence-Constrained Uncertainty Qualification (ECUQ), version 1.0.0

This document explains the design and architecture decisions behind ECUQ, the
patterns used and why, the recommended deployment options with their relative
costs, and all software testing carried out.

---

## 1. Problem and purpose

Integrated data systems often attach an uncertainty representation to a value
(for example "± a Gaussian error" or "somewhere between 1,840 and 2,600").
In practice, the representation is frequently chosen by habit rather than by
evidence: a Gaussian is assumed even when nothing is known about the shape of
the error, or an interval is published with bounds nobody can justify.

ECUQ reverses that order. Given the data-quality evidence that is actually
available (about completeness, staleness or semantic inconsistency), it
determines which candidate uncertainty representations that evidence can
justify, and explains why.

Each candidate representation receives one of four outcomes:

| Outcome | Meaning |
|---|---|
| `admissible` | Every assumption the representation relies on is supported by present, valid evidence. |
| `conditional` | Some assumptions are supported; the others lack evidence. |
| `unresolved` | There is not enough evidence to justify or reject the representation. |
| `unjustified` | At least one assumption is contradicted, or the evidence for it is invalid. |

Every result includes an assumption-by-assumption trace, so a user can see
exactly which evidence was used, which was missing and what was wrong, and a
list of next steps stating what evidence would make the representation
admissible. Assessments can be downloaded as a Markdown report.

### Scope

ECUQ performs **structural** qualification: it checks that required evidence
is present, correctly typed, within valid ranges and internally consistent.
It does not run statistical tests (for example, it does not test normality
from raw data). This scope limit is deliberate: it keeps every decision
explainable and makes the system's guarantees honest. Statistical evidence
can still be supplied as input; for example, a failed normality test is
recorded by marking `distributional_form` as contradicted.

---

## 2. Architecture

ECUQ is a layered web service built with Python 3.11 and FastAPI.

```mermaid
flowchart TB
    UI["Browser interface (/ui)"] --> API
    Client["API clients / Swagger (/docs)"] --> API
    API["API layer<br/>app/main.py"] --> Service["Assessment service<br/>assessment_service.py"]
    API --> Report["Report renderer<br/>report.py"]
    API --> Engine["Qualification engine<br/>qualification_engine.py"]
    Report --> Service
    Service --> Adapter["Evidence adapter<br/>evidence_adapter.py"]
    Service --> Engine
    Engine --> Registry["Assumption registry<br/>assumption_registry.py"]
    Registry --> Validators["Validators<br/>validators.py"]
    Engine --> Models["Domain models<br/>app/models/"]
```

| Layer | Location | Responsibility |
|---|---|---|
| Presentation | `app/static/index.html` | Browser interface: scenarios, editable evidence, evidence map, verdict cards with next steps, report download, requirements reference. |
| API | `app/main.py`, `app/models/api.py` | Validate HTTP requests, call services, return typed responses. Contains no qualification logic. |
| Assessment service | `app/services/assessment_service.py` | Runs a full assessment (adapter, then engine for each representation, then summary). Shared by `/assess` and `/assess/report` so on-screen results and reports always agree. |
| Report | `app/services/report.py` | Renders an assessment as a Markdown report. |
| Adapter | `app/services/evidence_adapter.py` | Convert structured `QualityEvidence` records into the flat evidence keys the engine checks; detect conflicting evidence. |
| Engine | `app/services/qualification_engine.py` | Apply one generic rule to every assumption, derive the overall outcome, and derive next steps from the trace. |
| Registry and validators | `app/services/assumption_registry.py`, `app/services/validators.py` | Define, for each representation, its assumptions, required evidence and validity checks. |
| Domain models | `app/models/` | Typed Pydantic models for evidence, representations, assessments and results. |

### Request flow for `POST /assess`

1. FastAPI validates the request body against `AssessmentRequest`. Invalid
   input (unknown evidence type, empty source, no evidence) is rejected with
   HTTP 422 before any logic runs.
2. The evidence adapter merges all records into one `EvidenceProfile`. If two
   records give different values for the same key, that key is marked as
   contradicted and the conflict is reported.
3. For each candidate representation, the engine looks up its assumptions in
   the registry and assesses each one:
   - a required key marked as contradicted → `unsupported`;
   - otherwise, a missing or empty required key → `unknown`;
   - otherwise, the assumption's validator runs; a reported problem →
     `unsupported`, no problem → `supported`.
4. The engine derives the overall outcome: any `unsupported` → `unjustified`;
   all `supported` → `admissible`; a mix of `supported` and `unknown` →
   `conditional`; otherwise `unresolved`.
5. For each unmet assumption, the engine adds a next step: provide the
   missing evidence, resolve the contradiction, or correct the invalid value.
6. The API returns every result plus a summary grouped by outcome.

### API endpoints

| Method and path | Purpose |
|---|---|
| `GET /` | Service information and links. |
| `GET /health` | Health check used by the hosting platform. |
| `GET /representations` | All representations with their assumptions and required evidence keys. |
| `GET /representations/{name}` | Requirements for one representation. |
| `POST /qualify` | Qualify one representation against raw evidence keys. |
| `POST /assess` | Qualify all (or selected) representations against structured evidence records. |
| `POST /assess/report` | Same assessment, returned as a downloadable Markdown report. |
| `GET /scenarios`, `GET /scenarios/{id}` | Built-in synthetic demonstration scenarios. |
| `GET /ui` | Browser interface. |
| `GET /docs` | Interactive OpenAPI documentation generated by FastAPI. |

---

## 3. Design decisions and patterns

### 3.1 Patterns used

**Layered architecture.** Presentation, API, services and models are kept
separate, and dependencies point in one direction only (towards the models).
*Why:* each layer can be tested in isolation, and the qualification logic can
be reused outside HTTP (for example in a batch job or a notebook) without
change.

**Registry pattern** (`AssumptionRegistry`). All knowledge about what each
representation requires lives in one place.
*Why:* the requirements are the core research content of ECUQ. Keeping them
in one explicit structure makes them easy to review, cite and extend, and
`GET /representations` exposes them directly to users.

**Strategy pattern** (validators). Each assumption has its own validation
function with a common signature, `(evidence) -> str | None`. The engine
calls whichever strategy the registry provides.
*Why:* an earlier version checked interval bounds with a hard-coded
`if representation == "bounded_interval"` inside the engine. That approach
needs an engine change for every new representation and had left the other
representations unvalidated (a Gaussian with a negative standard deviation
was accepted as admissible). With strategies, the engine contains no
representation-specific code, which follows the open/closed principle: new
representations are added in the registry without modifying the engine.

**Adapter pattern** (`evidence_adapter.build_profile`). Translates the
user-facing evidence model into the engine's input format.
*Why:* it decouples how evidence is collected and described from how it is
assessed. Either side can evolve independently.

**Service layer.** `AssessmentService` encapsulates the full assessment
workflow behind one method.
*Why:* the JSON endpoint and the report endpoint call the same service, so a
downloaded report can never disagree with what the user saw on screen, and
`main.py` stays a thin HTTP layer.

**Dependency injection.** `QualificationEngine` receives its registry through
its constructor (defaulting to the standard registry).
*Why:* tests can supply a custom registry (see
`test_assumption_without_validator_relies_on_presence_only`), and future
versions could load registries from configuration.

**Data Transfer Objects** (Pydantic models). All inputs and outputs are typed
models.
*Why:* validation happens automatically at the boundary, invalid requests get
clear 422 errors, and FastAPI generates accurate OpenAPI documentation from
the same models.

### 3.2 Key decisions

| Decision | Choice | Reasoning |
|---|---|---|
| Invalid but present evidence | Treated as `unsupported` → `unjustified`, not as a request error. | The evidence exists but undermines the assumption. That is a meaningful qualification result, not malformed input. Malformed requests (wrong structure, unknown representation) still return 422. |
| Empty values | Blank strings and empty lists count as missing. | They carry no evidential content; counting them as present let empty definitions produce `admissible`. |
| Identical semantic definitions | `unjustified`. | If both definitions are the same, there is no semantic conflict to represent. |
| Conflicting evidence records | The key becomes contradicted, and the conflict is reported. | Silently choosing one value would hide exactly the kind of uncertainty ECUQ exists to expose. |
| Contradicted keys a representation does not use | Ignored, with a warning from `/qualify`. | Prevents a typo from silently changing results, without blocking. In `/assess`, contradictions describe the whole profile, so per-representation warnings are suppressed as noise. |
| Minimum history for empirical distributions | 5 observations (`MIN_HISTORICAL_OBSERVATIONS`). | A transparent, configurable design threshold, not a claim of statistical adequacy. |
| Gaussian form labels | `gaussian` or `normal`, case-insensitive. | Accepts common naming without accepting arbitrary text. |
| Next steps | Derived from the assessment trace, one per unmet assumption. | Makes results actionable: users learn what evidence to collect, not only that evidence is lacking. Because steps are derived from the trace, they cannot contradict it. |
| Contradiction tracking | Each assessment records which required keys were contradicted. | Lets next steps distinguish "resolve a contradiction" from "correct an invalid value" without parsing explanation text. |
| Report format | Markdown. | Human-readable, renders on GitHub and in most tools, and diff-friendly for audit trails. |
| Statelessness | No database. | Every assessment is a pure function of its input, which makes results reproducible and the service trivially scalable. Persistence is listed as future work. |

### 3.3 Technology choices

| Technology | Reason |
|---|---|
| Python 3.11 | Widely used for data-quality and research tooling; modern type hints. |
| FastAPI | Request validation and interactive OpenAPI documentation generated from type hints; high performance; small codebase. |
| Pydantic v2 | Declarative validation and serialization of all domain and API models. |
| Uvicorn | Production-ready ASGI server, supported directly by Render. |
| Vanilla HTML/JS interface | No build step or framework dependency, so the interface ships inside the same service and deploys with it. |
| pytest, pytest-cov | Concise tests, parametrization for edge cases, line and branch coverage. |
| Ruff | Fast linting, including import order and common bug patterns. |
| GitHub Actions | CI integrated with the repository and pull requests. |
| Render | Free tier for Python web services, deploy from Git, infrastructure as code (`render.yaml`). |

---

## 4. Deployment

### 4.1 Current deployment

ECUQ is deployed to a Render free web service, defined in `render.yaml`:

- Build: `pip install -r requirements.txt` (runtime dependencies only).
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Health check: `GET /health`.
- Continuous delivery: `autoDeployTrigger: checksPass`, so Render deploys a
  commit on `main` only after the GitHub Actions checks pass.

### 4.2 Recommended options and relative cost

Prices were checked in October 2026 and should be re-checked before
purchasing.

| Option | Approximate cost | Advantages | Drawbacks | Recommended for |
|---|---|---|---|---|
| Render free web service | $0 | No cost, Git-based deploys, HTTPS included. | Sleeps after 15 minutes idle; first request after that takes about a minute; shared 750 free hours per month. | Demonstration, coursework, early research use. |
| Render Starter instance | About $7 per month | Always on, no cold start, same configuration. | Small instance (512 MB). | Low-traffic production use by a research group or team. |
| Render Standard instance | About $25 per month | More memory and CPU. | Higher fixed cost. | Heavier or organization-wide use. |
| Other cloud container platforms (for example AWS App Runner, Azure Container Apps, Google Cloud Run) | Usage-based; low for light traffic | Scale to zero, enterprise integration. | More configuration; costs less predictable. | Organizations already on that cloud. |
| On-premises (VM or container in an institution's data centre) | No hosting fee, but staff time, hardware and maintenance | Data never leaves the institution; full control. | Patching, monitoring and availability are the owner's responsibility. | Use with sensitive data, such as health or official statistics. |

**Recommendation.** Because ECUQ is stateless and lightweight, a single small
instance serves many users. For this project, the free tier is sufficient.
For real use, a Starter instance (about $7 per month) removes cold starts at
minimal cost. Where evidence describes sensitive data, an on-premises
deployment is preferable, because ECUQ has no external dependencies and runs
anywhere Python runs.

---

## 5. Testing

### 5.1 Strategy

| Level | What is tested | Why |
|---|---|---|
| Unit: validators | Every validator with valid, boundary and invalid inputs, plus the `is_present` and `is_finite_number` helpers. | Validators decide whether evidence is trustworthy; they must be correct at the edges (zero, negatives, NaN, infinity, booleans, blanks). |
| Unit: models | Creation of each evidence type; rejection of an empty source. | Confirms the boundary rejects invalid evidence descriptions. |
| Unit: registry | Supported representations and their required keys. | The registry is the specification of the system. |
| Unit: adapter | Key derivation, precedence, conflict detection, contradiction and limitation collection. | Conflicts must never be resolved silently. |
| Component: engine | Each of the four outcomes; every previously accepted invalid case; empty values; warnings; next steps for missing, contradicted and invalid evidence; behaviour with a custom registry. | Verifies the decision rule independently of HTTP. |
| Integration: API | Every endpoint through FastAPI's `TestClient`, including 404 and 422 error paths, and the browser interface being served. | Verifies the system as users call it. |
| Report | Report content for each scenario type, empty evidence, cell escaping, and the download endpoint's headers and error path. | Reports are audit artefacts; their content must match the assessment. |
| Scenario (end to end) | Each built-in scenario produces its expected outcomes across all five representations. | These are the demonstration cases; they must stay correct as the code changes. |
| Regression | Reversed, equal, missing and non-numeric bounds; the six invalid inputs found during review. | Prevents previously fixed defects from returning. |
| Static analysis | Ruff linting on every push. | Catches unused imports, import-order problems and common bug patterns. |
| Manual | Interactive checks in `/docs` and `/ui`, including report download, mobile width (390 px, no horizontal page scroll) and dark mode. | Confirms usability, which automated tests do not cover. |

### 5.2 Test inventory

116 automated tests, all passing, with 100% line and branch coverage of `app/`.

| File | Tests | Focus |
|---|---|---|
| `tests/test_validators.py` | 40 | Validator edge cases (parametrized). |
| `tests/test_qualification_engine.py` | 22 | Decision rule, invalid and empty evidence, warnings, next steps, injected registry. |
| `tests/test_assessment_api.py` | 17 | Discovery, `/assess`, next steps, scenarios, request validation, UI. |
| `tests/test_qualification_api.py` | 12 | `/qualify` outcomes, request validation, interval regressions, warnings. |
| `tests/test_report.py` | 7 | Report content, escaping and download endpoint. |
| `tests/test_evidence_adapter.py` | 8 | Evidence profile construction and conflict detection. |
| `tests/test_evidence.py` | 4 | Evidence model creation and validation. |
| `tests/test_assumption_registry.py` | 4 | Registry content. |
| `tests/test_main.py` | 2 | Root and health endpoints. |

Coverage is enforced: `pyproject.toml` sets `fail_under = 95`, so CI fails if
coverage drops below 95%.

### 5.3 Continuous integration and delivery

On every push and pull request to `main`, GitHub Actions
(`.github/workflows/ci.yml`):

1. installs the pinned dependencies on Python 3.11;
2. runs `ruff check app tests`;
3. runs the full test suite with coverage.

Render deploys only commits whose checks pass, so a failing test blocks
deployment.

### 5.4 Running the tests locally

```bash
pip install -r requirements-dev.txt
ruff check app tests
python -m pytest -v --cov --cov-report=term-missing
```

### 5.5 Known limitations

- Qualification is structural, not statistical (see Scope).
- Thresholds such as the minimum history length are design choices and
  should be calibrated with domain experts.
- The registry is defined in code; domain experts cannot yet edit it
  without a code change.
- No authentication or persistence; the service is intended for synthetic
  or non-sensitive evidence in its current form.

---

## 6. Future work

- Statistical validators (for example goodness-of-fit tests computed from
  supplied samples) as an optional second stage.
- Registry definitions loaded from configuration files so domain experts can
  propose new representations without code changes.
- Additional evidence types (accuracy, provenance, linkage quality).
- Persistence of assessments, building on the downloadable report.
- Empirical evaluation with real integrated datasets and domain experts.
