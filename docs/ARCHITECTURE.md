# `api-archeology` Architecture

## Overview

`api-archeology` is a zero-dependency API evolution, deprecation, and contract-alignment gate (`dependencies = []`, Python 3.11+ stdlib only). It prevents silent breaking changes, missed **RFC 8594 `Sunset`** HTTP header windows, and spec-to-code drift across polyglot releases by combining five deterministic primitives: a **Lindy stability scorer**, an **RFC 8594 Sunset validator**, a **schema differ**, an **MDD bijective linter**, and a **polyglot version lock**.

The package exposes a 6-subcommand CLI (`api-archeology`) and a stdio JSON-RPC 2.0 MCP server (`api-archeology-mcp`, `MCP 2026-07-28`) with zero external network calls or telemetry.

## Dual-Plane System Architecture

```text
  API Metadata | RFC 8594 Sunset Headers | Schemas | MDD Lists | Polyglot Lock
                                      |
                                      v
  +--------------------------------------------------------------------------+
  |      Public Surface: CLI (api-archeology) | Python SDK | MCP Server      |
  |  stability | sunset | schema-diff | mdd-lint | polyglot-lock |           |
  |  verify-license  |  api-archeology-mcp (stdio JSON-RPC 2.0)              |
  +-----------------------------------+--------------------------------------+
                                      |
                                      v
  +--------------------------------------------------------------------------+
  |         Deterministic Engine (src/api_archeology/engine.py)              |
  |  score_veteran_stability()     |  validate_sunset_headers()              |
  |  diff_api_schema()             |  check_mdd_bijective_lint()             |
  |  check_polyglot_lock()                                                   |
  +-----------------------------------+--------------------------------------+
                                      |
                                      v
      Typed Report Dataclasses (models.py) -> JSON / Deterministic Exit Code
```

## Module & Symbol Responsibilities

| Path / Component | Key Symbols / Commands | Responsibility |
| :--- | :--- | :--- |
| `src/api_archeology/engine.py` | `score_veteran_stability()`, `validate_sunset_headers()`, `diff_api_schema()`, `check_mdd_bijective_lint()`, `check_polyglot_lock()` | Implements Lindy stability scoring, RFC 8594 Sunset header validation, lightweight dict schema diffing, 4-way MDD bijective linting, and polyglot version/hash lock verification. |
| `src/api_archeology/models.py` | Typed report dataclasses | Structured, immutable reports for stability tiers, sunset compliance, schema diffs, MDD lint results, and polyglot lock state. |
| `src/api_archeology/cli.py` | `stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`, `verify-license` | Deterministic CLI interface emitting repeatable JSON and exit codes for CI/CD gates. |
| `src/api_archeology/mcp_server.py` | `api-archeology-mcp` | Exposes bounded local API-archeology checks over stdio JSON-RPC 2.0 (`MCP 2026-07-28`). |
| `examples/quickstart.py` | Runnable end-to-end script | Exercises `score_veteran_stability`, `diff_api_schema`, `check_mdd_bijective_lint`, and `check_polyglot_lock`. |

## Five Core Primitives

1. **Lindy Stability Scorer (`score_veteran_stability`):** Quantifies operational maturity from `age_days`, `incidents`, and `uptime`, assigning a `lindy_score` and stability `tier`.
2. **RFC 8594 Sunset Validator (`validate_sunset_headers`):** Verifies deprecation/sunset date windows and header formatting before retiring endpoints.
3. **Schema Differ (`diff_api_schema`):** Detects breaking vs. additive field changes between lightweight flat/typed schema dicts (`old` vs. `new`).
4. **MDD Bijective Linter (`check_mdd_bijective_lint`):** Confirms bijective alignment across four requirement/spec/code/test identifier lists so no requirement silently drifts unimplemented or untested.
5. **Polyglot Version Lock (`check_polyglot_lock`):** Checks that companion language packages (e.g., Python, Rust, TypeScript) stay synchronized on identical `version` and `schema_sha` digests.

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Breaking field removal shipped silently | Downstream client outages (Hyrum's Law) | 9 | Unchecked schema change in PR | 4 | `diff_api_schema()` | Fail CI when `breaking` is `True`; pair with `oasdiff` for full OpenAPI 3.x |
| Endpoint retired without RFC 8594 notice | Broken integrations & SLA breaches | 8 | Missing/past `Sunset` header window | 3 | `validate_sunset_headers()` | Gate deprecation PRs on valid RFC 8594 headers |
| Polyglot SDK version / schema drift | Mismatched Python/Rust/TS clients | 8 | Independent manual version bumps | 4 | `check_polyglot_lock()` | Verify identical `version` and `schema_sha` across targets |
| Untraced requirement in MDD cycle | Missing test or dead spec entry | 7 | One-sided edit to spec or tests | 3 | `check_mdd_bijective_lint()` | Enforce 4-way set bijection prior to release |
| Unstable endpoint promoted to critical | Cascading production incidents | 7 | Skipping maturity scoring | 3 | `score_veteran_stability()` | Require high `lindy_score` tier for core dependencies |

## Operational Boundaries & Non-Goals

- **Not a Full OpenAPI 3.1 / GraphQL / Protobuf AST Parser:** For deep nested OpenAPI 3.0–3.2 diffs use **`oasdiff/oasdiff`**; for Protobuf/gRPC use **`bufbuild/buf`**.
- **Not Runtime API Gateway Inspection:** Evaluates static metadata, headers, and schemas offline rather than live proxy traffic.
- **Not an Automated Code Generator:** Validates contracts and alignment without generating client/server stubs.

## Verification Strategy

- `pytest` runs with `-W error` and Hypothesis property tests under `tests/`.
- `ruff check .` (`line-length = 100`) and `mypy --strict` enforce style and typing (`py.typed`).
- `examples/quickstart.py` verifies all primary exported functions end to end.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.11–3.13 | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| CLI (`api-archeology`) | Supported | 6 deterministic subcommands |
| MCP (`api-archeology-mcp`) | Supported | Stdio JSON-RPC 2.0 server (`MCP 2026-07-28`) |
| Air-Gapped CI | Supported | Zero network calls or external API keys |

## Additional Implementation Notes

- **Zero External Services:** Runs 100% locally with no SaaS API keys, brokers, or databases.
- **Apache-2.0 Dual Licensing:** Includes `LICENSE`, `NOTICE`, and `LICENSE-COMMERCIAL.md`.
- **Typed Dataclass Reports:** All engine outputs use typed dataclasses (`models.py`) and ship `py.typed`.
- **Strict Warning Policy:** `pytest` runs with `-W error` so regressions fail immediately.
- **Hyrum's Law Awareness:** Treats undocumented drift across requirements, specs, schemas, and polyglot versions as first-class breaking-change risks.
- **Fast Cold Start:** Single-command CLI execution completes in milliseconds on CI runners.
- **Composable CI Gate:** Pair `api-archeology` (stability, RFC 8594 Sunset, MDD bijection, polyglot lock) with `oasdiff` (full OpenAPI AST diff) and `spectral` (style linting).
- **Minimal Attack Surface:** Pure Python standard library eliminates transitive dependency CVEs.
- **Cross-Platform:** Runs identically on Linux, macOS, and Windows workstations.
- **Deterministic JSON:** Field ordering and exit codes remain stable for automated release pipelines.
- **Clean Packaging:** Configured via `pyproject.toml` with `setuptools>=75.0.0`.
- **Interactive Lab:** Paired with browser demo at `https://skupriienko.github.io/api-archeology/`.
- **Clear Non-Goals:** Keeps OpenAPI codegen, GraphQL AST parsing, and runtime gateway proxying strictly out of scope.
- **No Telemetry:** Never transmits API schemas, stability metrics, or version locks externally.
- **Modular Test Suite:** Unit, integration, and Hypothesis property tests live under `tests/`.
- **Strict Type Safety:** Passes `mypy --strict` across Python 3.11–3.13 (`py.typed`).
- **Deterministic Outputs:** Repeated executions on identical inputs produce identical JSON and exit codes.
- **Clean Subcommands:** `stability`, `sunset`, `schema-diff`, `mdd-lint`, `polyglot-lock`, `verify-license`.
- **Lightweight Container Fit:** Runs effortlessly inside minimal Python 3.11+ CI images.
- **Clear Failure Diagnostics:** Reports exact mismatched keys, missing MDD IDs, or expired RFC 8594 dates.
- **Zero Background Daemons:** Executes synchronously and exits cleanly with zero lingering processes.
- **Safe Local Operation:** Never mutates caller files, repositories, or external API gateways.
- **RFC 8594 Compliance:** Validates `Sunset` header dates and deprecation notice windows deterministically.
- **Polyglot Alignment:** Detects version and `schema_sha` divergence across companion language SDKs.
- **Bijective Completeness:** Confirms 4-way set equality across requirements, specs, implementation, and tests.
- **Apache-2.0 Open Core:** Clear permissive license (`LICENSE`, `NOTICE`) with commercial enterprise option.
- **CI/CD Ready:** Plugs cleanly into GitHub Actions, GitLab CI, and pre-release tagging gates.
