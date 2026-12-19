"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28)."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    check_mdd_bijective_lint,
    check_polyglot_lock,
    diff_api_schema,
    score_veteran_stability,
    validate_sunset_headers,
)
from .license_guard import verify_license_token

SERVER_NAME = "api-archeology-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "vet_stability_score",
        "description": "Compute Lindy-weighted stability score for a legacy API endpoint.",
        "inputSchema": {
            "type": "object",
            "required": ["age_days"],
            "properties": {
                "age_days": {"type": "integer"},
                "incidents": {"type": "integer"},
                "uptime": {"type": "number"},
            },
        },
    },
    {
        "name": "vet_sunset_validate",
        "description": "Validate RFC 8594 Deprecation and Sunset headers.",
        "inputSchema": {
            "type": "object",
            "required": ["headers"],
            "properties": {
                "headers": {"type": "object"},
                "now_date": {"type": "string"},
                "min_notice_days": {"type": "integer"},
            },
        },
    },
    {
        "name": "vet_schema_diff_guard",
        "description": "Detect breaking removals or type changes between old and new API schemas.",
        "inputSchema": {
            "type": "object",
            "required": ["old_schema", "new_schema"],
            "properties": {"old_schema": {"type": "object"}, "new_schema": {"type": "object"}},
        },
    },
    {
        "name": "vet_mdd_bijective_lint",
        "description": "Enforce spec->plan->test->code bijective invariant gate.",
        "inputSchema": {
            "type": "object",
            "required": ["spec_ids", "plan_ids", "test_ids", "code_ids"],
            "properties": {
                "spec_ids": {"type": "array"},
                "plan_ids": {"type": "array"},
                "test_ids": {"type": "array"},
                "code_ids": {"type": "array"},
            },
        },
    },
    {
        "name": "vet_polyglot_lock",
        "description": "Verify cross-language semantic-version and schema-digest parity lock.",
        "inputSchema": {
            "type": "object",
            "required": ["manifests"],
            "properties": {"manifests": {"type": "array"}},
        },
    },
    {
        "name": "vet_verify_license",
        "description": "Verify Community Seed or commercial HMAC-SHA256 license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "vet_stability_score":
        return score_veteran_stability(
            int(args["age_days"]),
            incidents=int(args.get("incidents", 0)),
            uptime=float(args.get("uptime", 0.999)),
        )
    if name == "vet_sunset_validate":
        raw_date = args.get("now_date")
        return validate_sunset_headers(
            dict(args["headers"]),
            now_date=str(raw_date) if raw_date is not None else None,
            min_notice_days=int(args.get("min_notice_days", 30)),
        )
    if name == "vet_schema_diff_guard":
        return diff_api_schema(dict(args["old_schema"]), dict(args["new_schema"]))
    if name == "vet_mdd_bijective_lint":
        return check_mdd_bijective_lint(
            [str(x) for x in args["spec_ids"]],
            [str(x) for x in args["plan_ids"]],
            [str(x) for x in args["test_ids"]],
            [str(x) for x in args["code_ids"]],
        )
    if name == "vet_polyglot_lock":
        return check_polyglot_lock(list(args["manifests"]))
    if name == "vet_verify_license":
        raw_tok = args.get("token")
        return verify_license_token(str(raw_tok) if raw_tok is not None else None)
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
