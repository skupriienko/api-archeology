"""End-to-end integration tests for CLI and MCP stdio server."""

from __future__ import annotations

import io
import json

import pytest

from api_archeology.cli import main as cli_main
from api_archeology.mcp_server import PROTOCOL_VERSION, run_stdio_server


def test_integration_cli_all_subcommands(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli_main(["stability", "--age-days", "400", "--incidents", "1"]) == 0
    assert "lindy_score" in json.loads(capsys.readouterr().out)

    assert (
        cli_main(
            [
                "sunset",
                "--headers",
                '{"Deprecation":"true","Sunset":"2027-06-01"}',
                "--now-date",
                "2026-12-07",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["passed"] is True

    assert cli_main(["schema-diff", "--old", '{"id":"int"}', "--new", '{"id":"str"}']) == 1
    assert json.loads(capsys.readouterr().out)["breaking"] is True

    assert (
        cli_main(
            [
                "mdd-lint",
                "--spec",
                '["R1"]',
                "--plan",
                '["R1"]',
                "--tests",
                '["R1"]',
                "--code",
                '["R1"]',
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["passed"] is True

    assert (
        cli_main(
            [
                "polyglot-lock",
                "--manifests",
                '[{"lang":"py","version":"1.0","schema_sha":"s1"},{"lang":"rs","version":"1.0","schema_sha":"s1"}]',
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["locked"] is True

    assert cli_main(["verify-license"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True


def test_integration_mcp_stdio_tools() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "vet_schema_diff_guard",
                "arguments": {
                    "old_schema": {"id": "int", "name": "str"},
                    "new_schema": {"id": "int"},
                },
            },
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)

    responses = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(responses) == 4
    assert responses[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(responses[2]["result"]["tools"]) >= 4
    payload = json.loads(responses[3]["result"]["content"][0]["text"])
    assert payload["breaking"] is True
