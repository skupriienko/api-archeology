"""Core Veteran-API, MDD Linter, and Polyglot Lock engines."""

from __future__ import annotations

import math
from datetime import UTC, date, datetime
from typing import Any

from .models import (
    MddLintReport,
    PolyglotLockReport,
    SchemaDiffReport,
    SunsetValidationReport,
    VeteranStabilityReport,
)


def score_veteran_stability(
    age_days: int, incidents: int = 0, uptime: float = 0.999
) -> dict[str, Any]:
    """Compute Lindy-weighted stability score for a legacy API endpoint (#158)."""
    if age_days < 0 or incidents < 0:
        raise ValueError("age_days and incidents must be non-negative")
    if not (0.0 <= uptime <= 1.0):
        raise ValueError("uptime must be between 0.0 and 1.0")

    lindy_base = min(1.0, math.log1p(age_days) / math.log1p(1095.0))
    incident_penalty = math.exp(-0.25 * incidents)
    score = round(100.0 * (0.45 * lindy_base + 0.35 * uptime + 0.20 * incident_penalty), 3)

    if score >= 85.0:
        tier = "VETERAN_ROCK_SOLID"
    elif score >= 65.0:
        tier = "BATTLE_TESTED"
    else:
        tier = "FRAGILE_LEGACY"

    report = VeteranStabilityReport(
        age_days=age_days,
        incidents=incidents,
        uptime=uptime,
        lindy_score=score,
        tier=tier,
    )
    return report.to_dict()


def validate_sunset_headers(
    headers: dict[str, str],
    now_date: str | None = None,
    min_notice_days: int = 30,
) -> dict[str, Any]:
    """Validate RFC 8594 Deprecation and Sunset headers."""
    if min_notice_days < 0:
        raise ValueError("min_notice_days must be non-negative")

    norm = {k.lower(): v.strip() for k, v in headers.items()}
    has_dep = norm.get("deprecation", "").lower() in {"true", "1", "yes"} or bool(
        norm.get("deprecation")
    )
    raw_sunset = norm.get("sunset")
    has_sunset = bool(raw_sunset)
    ref_date = date.fromisoformat(now_date) if now_date else datetime.now(UTC).date()

    if not has_dep or not raw_sunset:
        report = SunsetValidationReport(
            has_deprecation=has_dep,
            has_sunset=has_sunset,
            sunset_date=raw_sunset,
            days_until_sunset=None,
            passed=False,
            reason="Both Deprecation and Sunset headers are required",
        )
        return report.to_dict()

    try:
        sunset_dt = date.fromisoformat(raw_sunset[:10])
    except ValueError:
        report = SunsetValidationReport(
            has_deprecation=has_dep,
            has_sunset=has_sunset,
            sunset_date=raw_sunset,
            days_until_sunset=None,
            passed=False,
            reason="Sunset header must be ISO date YYYY-MM-DD",
        )
        return report.to_dict()

    days_left = (sunset_dt - ref_date).days
    passed = days_left >= min_notice_days
    reason = (
        "Valid sunset notice window"
        if passed
        else f"Insufficient notice window ({days_left}d < {min_notice_days}d)"
    )
    report = SunsetValidationReport(
        has_deprecation=has_dep,
        has_sunset=has_sunset,
        sunset_date=sunset_dt.isoformat(),
        days_until_sunset=days_left,
        passed=passed,
        reason=reason,
    )
    return report.to_dict()


def diff_api_schema(old_schema: dict[str, str], new_schema: dict[str, str]) -> dict[str, Any]:
    """Detect breaking field removals or type changes between two API schemas."""
    removed = tuple(sorted(k for k in old_schema if k not in new_schema))
    added = tuple(sorted(k for k in new_schema if k not in old_schema))
    type_changes = tuple(
        {"field": k, "old_type": old_schema[k], "new_type": new_schema[k]}
        for k in sorted(old_schema)
        if k in new_schema and old_schema[k] != new_schema[k]
    )
    breaking = bool(removed or type_changes)
    report = SchemaDiffReport(
        breaking=breaking,
        removed_fields=removed,
        type_changes=type_changes,
        added_fields=added,
    )
    return report.to_dict()


def check_mdd_bijective_lint(
    spec_ids: list[str],
    plan_ids: list[str],
    test_ids: list[str],
    code_ids: list[str],
) -> dict[str, Any]:
    """Verify spec->plan->test->code bijective traceability (#271 MDD Linter)."""
    spec = {x.strip() for x in spec_ids if x.strip()}
    plan = {x.strip() for x in plan_ids if x.strip()}
    tests = {x.strip() for x in test_ids if x.strip()}
    code = {x.strip() for x in code_ids if x.strip()}

    missing_plan = tuple(sorted(spec - plan))
    missing_tests = tuple(sorted(spec - tests))
    missing_code = tuple(sorted(spec - code))
    orphan_code = tuple(sorted(code - spec))

    passed = not (missing_plan or missing_tests or missing_code or orphan_code)
    report = MddLintReport(
        passed=passed,
        spec_count=len(spec),
        missing_in_plan=missing_plan,
        missing_in_tests=missing_tests,
        missing_in_code=missing_code,
        orphan_code_ids=orphan_code,
    )
    return report.to_dict()


def check_polyglot_lock(manifests: list[dict[str, str]]) -> dict[str, Any]:
    """Verify cross-language semantic-version and schema-digest parity (#257 Polyglot Lock)."""
    if not manifests:
        raise ValueError("manifests must not be empty")

    expected_ver = str(manifests[0].get("version", "")).strip()
    expected_sha = str(manifests[0].get("schema_sha", "")).strip()
    drifts: list[dict[str, str]] = []

    for m in manifests[1:]:
        lang = str(m.get("lang", "unknown"))
        ver = str(m.get("version", "")).strip()
        sha = str(m.get("schema_sha", "")).strip()
        if ver != expected_ver or sha != expected_sha:
            drifts.append(
                {
                    "lang": lang,
                    "version": ver,
                    "schema_sha": sha,
                    "expected_version": expected_ver,
                    "expected_schema_sha": expected_sha,
                }
            )

    report = PolyglotLockReport(
        locked=len(drifts) == 0 and bool(expected_ver) and bool(expected_sha),
        manifest_count=len(manifests),
        expected_version=expected_ver,
        expected_schema_sha=expected_sha,
        drift_details=tuple(drifts),
    )
    return report.to_dict()
