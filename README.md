# veteran-api-mdd-archeology

[![CI](https://github.com/skupriienko/veteran-api-mdd-archeology/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/veteran-api-mdd-archeology/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg)

Zero-dependency Lindy API stability scorer, sunset validator, breaking schema-diff guard, and spec-to-code bijective linter.

## Why It Exists & Architecture

Legacy APIs break consumers when undocumented fields vanish, sunset headers are malformed, or specs drift from implementation. `veteran-api-mdd-archeology` scores Lindy stability, validates RFC-style sunset policies, guards against breaking schema diffs, and enforces spec-to-plan-to-test-to-code bijective invariants.

### Module Layout

- `engine.py` — Stability scoring, sunset validation, schema diff guard, MDD bijective linting, and polyglot lock checks.
- `models.py` — Immutable diagnostic report dataclasses.
- `cli.py` & `mcp_server.py` — CLI (`stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`) and MCP server.
- `license_guard.py` — Commercial license verification.

## Installation

```bash
pip install "git+https://github.com/skupriienko/veteran-api-mdd-archeology.git"
```

## Quickstart

### CLI

```bash
veteran-api-mdd-archeology stability --age-years 6 --breaking-changes 0 --consumers 120
veteran-api-mdd-archeology schema-diff --old old.json --new new.json
veteran-api-mdd-archeology mdd-lint --input manifest.json
```

Available CLI subcommands: `stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`, `verify-license`.

### Python API

```python
from veteran_api_mdd_archeology.engine import score_veteran_stability, guard_schema_diff

print(score_veteran_stability(age_years=6.0, breaking_changes=0, consumers=120))
print(guard_schema_diff({"id": "str"}, {"id": "str", "name": "str"}))
```

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "veteran-api-mdd-archeology": {
      "command": "veteran-api-mdd-archeology-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `vet_stability_score`, `vet_sunset_validate`, `vet_schema_diff_guard`, `vet_mdd_bijective_lint`, `vet_polyglot_lock`, `vet_verify_license`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` with deterministic outputs and zero external network calls.

## Development & Verification

```bash
pytest -q
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
