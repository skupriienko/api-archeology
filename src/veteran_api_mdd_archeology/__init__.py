"""veteran-api-mdd-archeology: Veteran-API, MDD Linter, and Polyglot Lock."""
from __future__ import annotations

from .engine import (
    check_mdd_bijective_lint,
    check_polyglot_lock,
    diff_api_schema,
    score_veteran_stability,
    validate_sunset_headers,
)
from .license_guard import issue_offline_token, verify_license_token

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "check_mdd_bijective_lint",
    "check_polyglot_lock",
    "diff_api_schema",
    "issue_offline_token",
    "score_veteran_stability",
    "validate_sunset_headers",
    "verify_license_token",
]
