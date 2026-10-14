"""Render an assessment as a Markdown report for audit and sharing."""

from datetime import UTC, datetime

from app.models.api import AssessmentResponse
from app.models.qualification import QualificationStatus

_STATUS_LABELS = {
    QualificationStatus.ADMISSIBLE: "Admissible",
    QualificationStatus.CONDITIONAL: "Conditional",
    QualificationStatus.UNRESOLVED: "Unresolved",
    QualificationStatus.UNJUSTIFIED: "Unjustified",
}


def _name(key: str) -> str:
    return key.replace("_", " ")


def _cell(value: object) -> str:
    """Make a value safe to place inside a Markdown table cell."""
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_markdown(
    assessment: AssessmentResponse,
    generated_at: datetime | None = None,
) -> str:
    timestamp = (generated_at or datetime.now(UTC)).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# ECUQ assessment report",
        "",
        f"Generated: {timestamp}",
        "",
        "## Summary",
        "",
        "| Outcome | Representations |",
        "|---|---|",
    ]
    for status, label in _STATUS_LABELS.items():
        names = ", ".join(_name(r) for r in assessment.summary[status]) or "None"
        lines.append(f"| {label} | {names} |")

    lines += ["", "## Evidence", ""]
    lines.append("Sources: " + (", ".join(assessment.sources) or "None"))
    lines.append("")
    if assessment.evidence_keys:
        lines += ["| Evidence key | Value |", "|---|---|"]
        for key, value in sorted(assessment.evidence_keys.items()):
            lines.append(f"| {_cell(key)} | {_cell(repr(value))} |")
    else:
        lines.append("No evidence keys were derived.")

    if assessment.conflicts or assessment.contradicted_evidence_keys:
        lines += ["", "### Conflicts and contradictions", ""]
        lines += [f"- {conflict}" for conflict in assessment.conflicts]
        contradicted = ", ".join(sorted(assessment.contradicted_evidence_keys))
        lines.append(f"- Contradicted evidence keys: {contradicted}")

    if assessment.limitations:
        lines += ["", "### Stated limitations", ""]
        lines += [f"- {limitation}" for limitation in assessment.limitations]

    lines += ["", "## Results by representation"]
    for result in assessment.results:
        lines += [
            "",
            f"### {_name(result.representation)}: "
            f"{_STATUS_LABELS[result.status]}",
            "",
            result.explanation,
            "",
            "| Assumption | Support | Explanation |",
            "|---|---|---|",
        ]
        for assessed in result.assessments:
            lines.append(
                f"| {_name(assessed.assumption_key)} | {assessed.support.value} "
                f"| {_cell(assessed.explanation)} |"
            )
        if result.next_steps:
            lines += ["", "Next steps:", ""]
            lines += [f"- {step}" for step in result.next_steps]

    lines += [
        "",
        "---",
        "",
        "ECUQ checks are structural: presence, type, range and consistency of "
        "evidence. They do not establish statistical validity.",
        "",
    ]
    return "\n".join(lines)
