# api-archeology

> Prevent silent breaking API changes, missed RFC 8594 sunset windows, and spec-to-code drift: Lindy stability scorer, RFC 8594 Sunset validator, schema differ, MDD bijective linter, and polyglot version lock.


[![CI](https://github.com/skupriienko/api-archeology/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/api-archeology/actions/workflows/ci.yml) ![Version v1.0.1](https://img.shields.io/badge/version-v1.0.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## The Problem
Prevent silent breaking API changes, missed RFC 8594 sunset windows, and spec-to-code drift: Lindy stability scorer, RFC 8594 Sunset validator, schema differ, MDD bijective linter, and polyglot version lock.

## Installation

```bash
pip install -e .
```

## Quickstart

Run the verified quickstart script:

```bash
python examples/quickstart.py
api-archeology --help
```

```python
"""Quickstart example for api-archeology."""

from api_archeology import (
    check_mdd_bijective_lint,
    check_polyglot_lock,
    diff_api_schema,
    score_veteran_stability,
)

stab = score_veteran_stability(age_days=730, incidents=0, uptime=0.9999)
assert stab["lindy_score"] > 0

diff = diff_api_schema({"id": "str", "name": "str"}, {"id": "str", "name": "str", "role": "str"})
assert diff["breaking"] is False

mdd = check_mdd_bijective_lint(["R1"], ["R1"], ["R1"], ["R1"])
assert mdd["passed"] is True

lock = check_polyglot_lock([{"lang": "py", "version": "1.0.1", "schema_sha": "abc"}])
assert lock["locked"] is True
print("api-archeology quickstart OK:", stab["tier"])
```

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md) for the full specification.

| Component | Responsibility |
| :--- | :--- |
| `engine.py` | `score_veteran_stability`, `validate_sunset_headers`, `diff_api_schema`, `check_mdd_bijective_lint`, `check_polyglot_lock`. |
| `models.py` | Typed report dataclasses for stability, sunset, schema diff, MDD lint, and polyglot lock. |
| `cli.py` & `mcp_server.py` | CLI (`stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`, `verify-license`) and MCP server. |

- **CLI subcommands:** `stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`, `verify-license`
- **MCP server:** `api-archeology-mcp` (stdio JSON-RPC 2.0)

## Competitive Comparison Matrix

| Capability | `api-archeology` | `oasdiff/oasdiff` | `stoplightio/spectral` | `bufbuild/buf` | `Pact` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Deterministic local execution | Yes (`0` runtime deps) | Yes (Go binary) | Yes (Node.js) | Yes (Go binary) | Yes (broker optional) |
| Lindy stability + RFC 8594 Sunset | Built-in (`score_veteran_stability`, `validate_sunset_headers`) | No | Custom JSONPath | No | No |
| MDD bijective + polyglot version lock | Built-in (`check_mdd_bijective_lint`, `check_polyglot_lock`) | No | No | Protobuf only | Consumer contracts |
| Full OpenAPI 3.x / Protobuf AST diff | Lightweight dict schema diff | Full OpenAPI 3.0–3.2 | Linter (not differ) | Full Protobuf | Contract matching |
| Stdio MCP server | Built-in (`api-archeology-mcp`) | None | None | None | None |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for primary sources including Hyrum's Law and RFC 8594.

## When NOT to Use

- You need full OpenAPI 3.1 / GraphQL / Protobuf AST parsing (use `openapi-diff` or `buf`).
- You want runtime API gateway traffic inspection.
- You need automated code generation from specs.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
