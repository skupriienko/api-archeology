"""Immutable data models for veteran-api-mdd-archeology."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class VeteranStabilityReport:
    """Battle-scarred legacy endpoint stability score (#158 Veteran-API)."""

    age_days: int
    incidents: int
    uptime: float
    lindy_score: float
    tier: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class SunsetValidationReport:
    """RFC 8594 Deprecation/Sunset header validation output."""

    has_deprecation: bool
    has_sunset: bool
    sunset_date: str | None
    days_until_sunset: int | None
    passed: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class SchemaDiffReport:
    """Breaking-schema diff guard output."""

    breaking: bool
    removed_fields: tuple[str, ...]
    type_changes: tuple[dict[str, str], ...]
    added_fields: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class MddLintReport:
    """MDD Linter (#271) spec->plan->test->code bijective invariant gate."""

    passed: bool
    spec_count: int
    missing_in_plan: tuple[str, ...]
    missing_in_tests: tuple[str, ...]
    missing_in_code: tuple[str, ...]
    orphan_code_ids: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PolyglotLockReport:
    """Polyglot Lock (#257) cross-language schema/version parity report."""

    locked: bool
    manifest_count: int
    expected_version: str
    expected_schema_sha: str
    drift_details: tuple[dict[str, str], ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
