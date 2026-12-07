# veteran-api-mdd-archeology

Zero-dependency Python 3.11+ API Evolution & Manifesto-Driven Development toolkit consolidating three BWI concepts:

1. **#158 Veteran-API**: Battle-scarred legacy endpoint stability scorer, RFC 8594 `Deprecation`/`Sunset` header validator, and breaking-schema diff guard.
2. **#271 MDD Linter**: Manifesto-Driven Development `spec -> plan -> test -> code` bijective invariant pre-commit gate.
3. **#257 Polyglot Lock**: Cross-language schema-digest and semantic-version parity lock verifier.

## Verification

```bash
PYTHONPATH=src pytest -W error
ruff check .
mypy --strict src
```

## CLI & MCP Server (`2026-07-28`)

- CLI: `veteran-api-mdd-archeology {stability,sunset,schema-diff,mdd-lint,polyglot-lock,verify-license}`
- MCP: `veteran-api-mdd-archeology-mcp` (stdio JSON-RPC 2.0, 4 MiB guard, 6 tools)

## Licensing

Open-Core Dual-Contour Model: **Apache-2.0** ([`LICENSE`](LICENSE)) + **Common Paper Software License Agreement v1.0** ([`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md)).
