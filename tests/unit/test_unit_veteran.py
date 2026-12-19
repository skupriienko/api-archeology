"""Unit tests for api-archeology engines and license guard."""

from __future__ import annotations

import pytest

from api_archeology.engine import (
    check_mdd_bijective_lint,
    check_polyglot_lock,
    diff_api_schema,
    score_veteran_stability,
    validate_sunset_headers,
)
from api_archeology.license_guard import issue_offline_token, verify_license_token


def test_veteran_stability_scoring() -> None:
    rock = score_veteran_stability(age_days=1095, incidents=0, uptime=0.9999)
    assert rock["tier"] == "VETERAN_ROCK_SOLID"
    assert rock["lindy_score"] >= 95.0

    fragile = score_veteran_stability(age_days=5, incidents=10, uptime=0.80)
    assert fragile["tier"] == "FRAGILE_LEGACY"


def test_sunset_header_validation() -> None:
    ok = validate_sunset_headers(
        {"Deprecation": "true", "Sunset": "2027-06-01"}, now_date="2026-12-07"
    )
    assert ok["passed"] is True

    too_soon = validate_sunset_headers(
        {"Deprecation": "true", "Sunset": "2026-12-10"}, now_date="2026-12-07"
    )
    assert too_soon["passed"] is False

    missing = validate_sunset_headers({"Deprecation": "true"})
    assert missing["passed"] is False


def test_schema_diff_guard() -> None:
    non_breaking = diff_api_schema({"id": "int"}, {"id": "int", "email": "str"})
    assert non_breaking["breaking"] is False
    assert non_breaking["added_fields"] == ("email",)

    breaking = diff_api_schema({"id": "int", "name": "str"}, {"id": "str"})
    assert breaking["breaking"] is True
    assert breaking["removed_fields"] == ("name",)
    assert len(breaking["type_changes"]) == 1


def test_mdd_bijective_lint_and_polyglot_lock() -> None:
    ok = check_mdd_bijective_lint(["R1", "R2"], ["R1", "R2"], ["R1", "R2"], ["R1", "R2"])
    assert ok["passed"] is True

    drift = check_mdd_bijective_lint(["R1", "R2"], ["R1"], ["R1", "R2"], ["R1", "R3"])
    assert drift["passed"] is False
    assert drift["missing_in_plan"] == ("R2",)
    assert drift["orphan_code_ids"] == ("R3",)

    locked = check_polyglot_lock(
        [
            {"lang": "python", "version": "1.2.0", "schema_sha": "abc123"},
            {"lang": "rust", "version": "1.2.0", "schema_sha": "abc123"},
        ]
    )
    assert locked["locked"] is True


def test_license_guard_tokens(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VETERAN_API_ENFORCE_LICENSE", raising=False)
    monkeypatch.delenv("VETERAN_API_LICENSE_TOKEN", raising=False)
    assert verify_license_token(None)["tier"] == "community_seed"

    tok = issue_offline_token("acme", "pro", secret="vet-sec")
    assert verify_license_token(tok, secret="vet-sec")["valid"] is True
    assert verify_license_token("vet_live_1234567890abcdef")["tier"] == "pro_live"
