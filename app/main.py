from fastapi import FastAPI


app = FastAPI(
    title="Evidence-Constrained Uncertainty Qualification",
    description=(
        "A software system for evaluating whether available data-quality "
        "evidence supports candidate uncertainty representations."
    ),
    version="0.1.0",
)


@app.get("/")
def read_root() -> dict[str, str]:
    """Return basic information confirming that the ECUQ service is running."""
    return {
        "system": "ECUQ",
        "status": "running",
        "message": "Evidence-Constrained Uncertainty Qualification service is available.",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    """Provide a lightweight endpoint for application health checks."""
    return {"status": "healthy"}