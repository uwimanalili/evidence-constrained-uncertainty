# Sprint 1: Foundation and vertical slice

**Dates:** REPLACE (start date) to REPLACE (end date)

## Sprint goal

Establish a reproducible development foundation for ECUQ and deliver the
first working web-service slice before implementing the qualification engine.

## Planned work

- Establish the repository and project structure.
- Configure the Python development environment.
- Create the FastAPI application.
- Implement basic service and health endpoints.
- Establish automated testing.
- Prepare the project for incremental ECUQ implementation.

## Completed work

- Created the ECUQ GitHub repository.
- Established the local Python 3.11.6 virtual environment.
- Added reproducible project dependencies.
- Created the FastAPI application.
- Implemented the root endpoint.
- Implemented the health-check endpoint.
- Verified interactive API documentation locally.
- Added automated API tests using pytest.
- Pushed tested development increments to GitHub.

## Verification

- `test_root_endpoint`: passed
- `test_health_endpoint`: passed
- Total: 2 passed

The application was also checked manually through the generated FastAPI
documentation interface.

## Sprint review

Sprint 1 established a functioning and testable web-service foundation. The
core ECUQ qualification logic was not yet implemented, so the next increment
moved from infrastructure to the research contribution.

## Next sprint focus

Sprint 2 introduces the first ECUQ workflow: evidence model, candidate
representation, assumption checking, qualification result and explanation.
