"""Fuzz and resilience tests for veteran-api-mdd-archeology."""
from __future__ import annotations

import io
import json

import pytest

from veteran_api_mdd_archeology.engine import (
    check_polyglot_lock,
    score_veteran_stability,
    validate_sunset_headers,
)
from veteran_api_mdd_archeology.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_invalid_inputs_rejected() -> None:
    with pytest.raises(ValueError):
        score_veteran_stability(-1)
    with pytest.raises(ValueError):
        score_veteran_stability(10, uptime=1.5)
    with pytest.raises(ValueError):
        check_polyglot_lock([])

    bad_date = validate_sunset_headers({"Deprecation": "true", "Sunset": "not-a-date"})
    assert bad_date["passed"] is False


def test_fuzz_mcp_invalid_json_and_4mib_guard() -> None:
    oversized = "{" + ("q" * (MAX_STDIN_LINE_BYTES + 16)) + "}\n"
    stdin = io.StringIO("{not-json\n" + oversized)
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 2
    assert lines[0]["error"]["code"] == -32700
    assert lines[1]["error"]["code"] == -32600


def test_fuzz_mcp_unknown_method() -> None:
    stdin = io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 5, "method": "bad/method"}) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    resp = json.loads(stdout.getvalue().strip())
    assert resp["error"]["code"] == -32601
