---
name: veteran-api-mdd-archeology
description: API Evolution & Manifesto-Driven Development toolkit: Veteran-API stability/sunset/schema-diff guard, MDD Linter spec->plan->test->code bijective gate, and Polyglot Lock parity verifier.
---

# veteran-api-mdd-archeology

Use this skill to score legacy API stability, validate RFC 8594 Sunset headers and breaking schema diffs, enforce Manifesto-Driven Development (MDD) traceability, and verify cross-language polyglot version/schema locks.

## CLI Usage

```bash
veteran-api-mdd-archeology stability --age-days 720 --incidents 1 --uptime 0.9995
veteran-api-mdd-archeology sunset --headers '{"Deprecation":"true","Sunset":"2027-06-01"}' --now-date 2026-12-07
veteran-api-mdd-archeology schema-diff --old '{"id":"int","name":"str"}' --new '{"id":"str"}'
veteran-api-mdd-archeology mdd-lint --spec '["REQ-1"]' --plan '["REQ-1"]' --tests '["REQ-1"]' --code '["REQ-1"]'
veteran-api-mdd-archeology polyglot-lock --manifests '[{"lang":"python","version":"1.2.0","schema_sha":"abc"},{"lang":"rust","version":"1.2.0","schema_sha":"abc"}]'
```

## MCP Server

Run `veteran-api-mdd-archeology-mcp` over stdio (JSON-RPC 2.0, MCP `2026-07-28`, 4 MiB guard).
Exposed tools: `vet_stability_score`, `vet_sunset_validate`, `vet_schema_diff_guard`, `vet_mdd_bijective_lint`, `vet_polyglot_lock`, `vet_verify_license`.
