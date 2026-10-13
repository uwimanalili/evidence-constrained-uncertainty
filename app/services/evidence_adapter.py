"""Translate structured data-quality evidence into engine evidence keys.

The qualification engine works on a flat mapping of evidence keys
(``lower_bound``, ``age``, ``definition_a`` ...). Users, however, supply
``QualityEvidence`` records describing completeness, staleness or semantic
inconsistency. This adapter (Adapter pattern) bridges the two and keeps
the engine independent of how evidence is collected.

Rules:
* Every key in an evidence record's ``context`` becomes an evidence key.
* Staleness evidence contributes its observed value as ``age`` and
  completeness evidence contributes ``completeness_ratio``, unless the
  context already provides those keys.
* Keys listed in ``contradicts`` are marked as contradicted.
* If two records supply different values for the same key, the evidence
  disagrees with itself: the key is marked as contradicted and the
  conflict is reported, rather than one value silently winning.
"""

from typing import Any

from pydantic import BaseModel, Field

from app.models.evidence import EvidenceType, QualityEvidence
from app.services.validators import is_finite_number

_DERIVED_KEYS = {
    EvidenceType.STALENESS: "age",
    EvidenceType.COMPLETENESS: "completeness_ratio",
}


class EvidenceProfile(BaseModel):
    """Flattened view of all supplied evidence, ready for qualification."""

    evidence: dict[str, Any] = Field(default_factory=dict)
    contradicted_evidence_keys: set[str] = Field(default_factory=set)
    conflicts: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)


def build_profile(records: list[QualityEvidence]) -> EvidenceProfile:
    profile = EvidenceProfile()

    for record in records:
        contributed = dict(record.context)

        derived_key = _DERIVED_KEYS.get(record.evidence_type)
        if (
            derived_key
            and derived_key not in contributed
            and is_finite_number(record.observed_value)
        ):
            contributed[derived_key] = record.observed_value

        for key, value in contributed.items():
            _merge(profile, key, value, record.source.system)

        profile.contradicted_evidence_keys.update(record.contradicts)
        profile.limitations.extend(record.limitations)

        if record.source.system not in profile.sources:
            profile.sources.append(record.source.system)

    return profile


def _merge(
    profile: EvidenceProfile,
    key: str,
    value: Any,
    source: str,
) -> None:
    if key not in profile.evidence:
        profile.evidence[key] = value
        return

    existing = profile.evidence[key]
    if existing != value and key not in profile.contradicted_evidence_keys:
        profile.contradicted_evidence_keys.add(key)
        profile.conflicts.append(
            f"Conflicting values for '{key}': {existing!r} and "
            f"{value!r} (latest from {source})."
        )
