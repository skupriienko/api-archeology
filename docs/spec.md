# api-archeology Technical Specification

**Version:** `1.0.1`  
**License:** `Apache-2.0`  
**Package:** `api_archeology`

## 1. Problem & Scope

Prevent silent breaking API changes, missed RFC 8594 sunset windows, and spec-to-code drift: Lindy stability scorer, RFC 8594 Sunset validator, schema differ, MDD bijective linter, and polyglot version lock.

## 2. Module Architecture

- **`engine.py`**: `score_veteran_stability`, `validate_sunset_headers`, `diff_api_schema`, `check_mdd_bijective_lint`, `check_polyglot_lock`.
- **`models.py`**: Typed report dataclasses for stability, sunset, schema diff, MDD lint, and polyglot lock.
- **`cli.py` & `mcp_server.py`**: CLI (`stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`, `verify-license`) and MCP server.

## 3. CLI & MCP Interface

- **CLI binary:** `api-archeology` (subcommands: `stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`, `verify-license`)
- **MCP server:** `api-archeology-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`)

## 4. Invariants

- Zero third-party runtime dependencies (`dependencies = []`).
- Deterministic outputs for identical inputs.
- Strict type checking (`mypy --strict`) and zero-warning test suite (`pytest -q`).
