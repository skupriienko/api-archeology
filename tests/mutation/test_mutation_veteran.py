"""Mutation sensitivity tests for api-archeology."""

from __future__ import annotations

import pytest

from api_archeology.engine import check_polyglot_lock, validate_sunset_headers
from api_archeology.license_guard import verify_license_token


def test_mutation_sunset_notice_boundary() -> None:
    headers = {"Deprecation": "true", "Sunset": "2027-01-06"}
    assert (
        validate_sunset_headers(headers, now_date="2026-12-07", min_notice_days=30)["passed"]
        is True
    )
    assert (
        validate_sunset_headers(headers, now_date="2026-12-08", min_notice_days=30)["passed"]
        is False
    )


def test_mutation_polyglot_lock_version_or_sha_mismatch() -> None:
    ver_drift = check_polyglot_lock(
        [
            {"lang": "python", "version": "1.0.0", "schema_sha": "aaa"},
            {"lang": "rust", "version": "1.0.2", "schema_sha": "aaa"},
        ]
    )
    assert ver_drift["locked"] is False

    sha_drift = check_polyglot_lock(
        [
            {"lang": "python", "version": "1.0.0", "schema_sha": "aaa"},
            {"lang": "rust", "version": "1.0.0", "schema_sha": "bbb"},
        ]
    )
    assert sha_drift["locked"] is False


def test_mutation_license_enforcement(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VETERAN_API_ENFORCE_LICENSE", "1")
    monkeypatch.delenv("VETERAN_API_LICENSE_TOKEN", raising=False)
    res = verify_license_token(None)
    assert res["valid"] is False
    assert res["tier"] == "unlicensed"
