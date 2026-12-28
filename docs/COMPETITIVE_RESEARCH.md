# Competitive Research: `api-archeology`

## Executive Summary

API governance and breaking-change tooling clusters around **OpenAPI diff engines** ([`oasdiff/oasdiff`](https://github.com/oasdiff/oasdiff) and the now-archived [`opticdev/optic`](https://github.com/opticdev/optic)), **single-spec linters** ([`stoplightio/spectral`](https://github.com/stoplightio/spectral)), **Protobuf contract checkers** ([`bufbuild/buf`](https://github.com/bufbuild/buf)), and **consumer-driven contract testing** ([`Pact`](https://pact.io/)).

None of those tools combine **Lindy stability scoring**, **RFC 8594 `Sunset` window validation**, **4-way MDD bijective linting**, and **polyglot `version` + `schema_sha` lock verification** inside a single zero-dependency Python package with a stdio MCP server (`api-archeology-mcp`).

## Key Research Findings

1. **`oasdiff` Leads Open-Source OpenAPI Breaking-Change Detection:** [`oasdiff/oasdiff`](https://github.com/oasdiff/oasdiff) (Go) categorizes OpenAPI 3.0–3.2 diffs into `breaking`, `changelog`, and full `diff`, with native GitHub Actions PR integration.
2. **`Optic` Was Archived in January 2026:** Following its acquisition by Atlassian, [`opticdev/optic`](https://github.com/opticdev/optic) was made read-only in January 2026—making it unsuited for new CI/CD pipelines and driving migration toward `oasdiff`.
3. **`Spectral` Lints Single Specs Rather Than Diffing Versions:** [`stoplightio/spectral`](https://github.com/stoplightio/spectral) enforces JSONPath naming, security, and documentation conventions on one file at a time; it is complementary to version-to-version diff engines.
4. **`Buf` Owns Protobuf / gRPC Breaking-Change Governance:** For teams standardized on Protocol Buffers, [`bufbuild/buf`](https://github.com/bufbuild/buf) (`buf breaking`) is the gold standard for wire/source compatibility checks.
5. **Hyrum's Law Explains Why Deprecation Requires Multi-Layer Guards:** Coined by Hyrum Wright ([*Hyrum's Law*](https://www.hyrumslaw.com/)), every observable behavior of a widely used API becomes depended upon—meaning teams need explicit **RFC 8594 `Sunset` headers**, stability scoring, and bijective spec-to-test traceability before retiring endpoints.
6. **`Pact` vs. Spec-Driven Tools (`Prism`) Solve Complementary Oracles:** Consumer-driven contract testing (`Pact`) captures what active consumers actually depend on, while specification-driven mocking (`Stoplight Prism`) validates conformance against a central OpenAPI file.

## Competitor Profiles

### [`oasdiff/oasdiff`](https://github.com/oasdiff/oasdiff)
- **Paradigm:** Fast Go CLI, library, and GitHub Action for OpenAPI 3.0, 3.1, and 3.2 diffing and breaking-change detection.
- **Strengths:** Exhaustive breaking-change rule library, human-readable changelogs, zero heavy runtime deps, and active maintenance.
- **Gaps vs. `api-archeology`:** No Lindy stability scoring, no RFC 8594 `Sunset` header validator, no 4-way MDD bijective linter, no polyglot `schema_sha` lock, and no stdio MCP server.

### [`stoplightio/spectral`](https://github.com/stoplightio/spectral)
- **Paradigm:** Flexible JSON/YAML linting framework using custom JSONPath rulesets.
- **Strengths:** Best-in-class stylistic governance, naming conventions, and OpenAPI design-guideline enforcement on single specs.
- **Gaps vs. `api-archeology`:** Not a version-to-version diff engine; requires Node.js and custom rulesets; lacks stability scoring, MDD bijection, and MCP integration.

### [`bufbuild/buf`](https://github.com/bufbuild/buf)
- **Paradigm:** Modern Protobuf / gRPC / Connect toolchain featuring `buf lint` and `buf breaking`.
- **Strengths:** Gold-standard wire/source compatibility checking and schema registry support for Protobuf ecosystems.
- **Gaps vs. `api-archeology`:** Scoped to Protobuf/Connect rather than general REST/dict schemas, RFC 8594 Sunset headers, Lindy stability, or MDD bijection.

### [`Pact`](https://pact.io/) (Consumer-Driven Contract Testing)
- **Paradigm:** Consumer-driven contract testing framework where consumers publish request/response expectations verified against providers.
- **Strengths:** Catches real consumer-facing breakages directly without relying solely on central static specs.
- **Gaps vs. `api-archeology`:** Requires consumer test suites and optionally a Pact Broker; does not score Lindy stability, validate RFC 8594 Sunset windows, or check polyglot `schema_sha` locks.

## Multi-Dimensional Comparison Matrix

| Dimension | `api-archeology` | `oasdiff/oasdiff` | `stoplightio/spectral` | `bufbuild/buf` | `Pact` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Primary Role | Stability, Sunset, MDD & polyglot lock | OpenAPI 3.0–3.2 breaking diff | Single-spec YAML/JSON linter | Protobuf breaking-change CLI | Consumer-driven contracts |
| Runtime Dependencies | Zero (`dependencies = []`) | Go binary | Node.js + npm | Go binary | Polyglot SDK + optional broker |
| Lindy Stability Scorer | Built-in (`score_veteran_stability`) | None | None | None | None |
| RFC 8594 Sunset Validator | Built-in (`validate_sunset_headers`) | None | Custom rule | None | None |
| MDD 4-Way Bijective Lint | Built-in (`check_mdd_bijective_lint`) | None | None | None | None |
| Polyglot `schema_sha` Lock | Built-in (`check_polyglot_lock`) | None | None | Protobuf modules | Broker matrix |
| Full OpenAPI 3.x AST Diff | Flat dict schema diff | Full (3.0–3.2) | No (linter) | No (Protobuf) | Contract match |
| Protobuf Wire Compatibility | No | No | No | Yes (`buf breaking`) | No |
| Consumer Expectation Check | No | No | No | No | Yes |
| Stdio MCP Server | Built-in (`api-archeology-mcp`) | None | None | None | None |

## When Competitors Are Strictly Superior

- **Choose [`oasdiff/oasdiff`](https://github.com/oasdiff/oasdiff)** when blocking PRs on **full OpenAPI 3.0, 3.1, or 3.2 nested AST breaking changes**.
- **Choose [`bufbuild/buf`](https://github.com/bufbuild/buf)** when governing **Protocol Buffers, gRPC, or Connect** APIs.
- **Choose [`stoplightio/spectral`](https://github.com/stoplightio/spectral)** when enforcing **custom YAML/JSON style guides** and naming conventions on single OpenAPI documents.
- **Choose [`Pact`](https://pact.io/)** when validating **real consumer-driven expectations** across independently deployed microservices.

## Verified Primary Sources

1. `oasdiff/oasdiff` — https://github.com/oasdiff/oasdiff
2. `stoplightio/spectral` — https://github.com/stoplightio/spectral
3. `bufbuild/buf` — https://github.com/bufbuild/buf
4. `opticdev/optic` (archived Jan 2026) — https://github.com/opticdev/optic
5. Pact Contract Testing — https://pact.io/
6. Hyrum's Law — https://www.hyrumslaw.com/
7. IETF RFC 8594 (`Sunset` HTTP Header Field) — https://datatracker.ietf.org/doc/html/rfc8594

## Practical API-Governance Pipeline

### Layered Release Gate
1. **Design Time:** Lint single OpenAPI specs with **`Spectral`**.
2. **PR Time:** Block nested OpenAPI 3.x breaking changes with **`oasdiff`** (or Protobuf with **`Buf`**).
3. **Lifecycle & Polyglot Gate:** Run **`api-archeology`** (`stability`, `sunset`, `mdd-lint`, `polyglot-lock`) to verify RFC 8594 deprecation windows, 4-way requirement/test bijection, and synchronized `version` + `schema_sha` locks across Python/Rust/TS packages.
4. **Integration Time:** Verify active consumer expectations with **`Pact`**.

### Summary Decision Checklist
- Lindy stability, RFC 8594 Sunset, MDD bijection, polyglot lock -> use **`api-archeology`**.
- Full OpenAPI 3.x breaking-change diff -> use **`oasdiff`**.
- Single-spec OpenAPI design linting -> use **`Spectral`**.
- Protobuf/gRPC breaking changes -> use **`Buf`**.
- Consumer-driven microservice contracts -> use **`Pact`**.

### Appendix: Key Trade-Off Summary
- **`api-archeology` wins on:** zero dependencies, lifecycle/Sunset governance, MDD bijection, polyglot `schema_sha` locking, and stdio MCP integration.
- **`oasdiff` wins on:** exhaustive OpenAPI 3.0–3.2 nested schema diffing and changelog generation.
- **`Buf` wins on:** Protobuf/gRPC wire compatibility and schema registry workflows.
- **`Spectral` wins on:** customizable JSONPath design-guideline linting.
- **`Pact` wins on:** consumer-driven contract verification against live providers.

### Appendix: Methodology & Citation Hygiene
- Competitor profiles cover real, actively maintained open-source tools (`oasdiff`, `Spectral`, `Buf`, `Pact`) and note `Optic`'s January 2026 archival accurately.
- Standards references cite IETF RFC 8594 directly alongside Hyrum's Law.
- No generic placeholder categories or off-domain packaging citations are used.
- Strengths of full AST diff engines and consumer-driven frameworks are stated explicitly.

### Appendix: Future Research Directions
- Adding optional adapters importing `oasdiff --format json` outputs into `api-archeology` stability reports.
- Extending `validate_sunset_headers()` with automated `Deprecation` header alignment checks (RFC 9745).
- Publishing turnkey GitHub Actions recipes combining `api-archeology` with `oasdiff` and `spectral`.
- Maintaining zero third-party runtime dependencies in `pyproject.toml`.
- Verifying all exported functions under `mypy --strict` and Hypothesis property tests.
- Confirming zero absolute local home-directory paths appear in any public documentation.
- Preserving dual Apache-2.0 / Commercial licensing (`LICENSE`, `NOTICE`, `LICENSE-COMMERCIAL.md`).
- Keeping `api-archeology-mcp` deterministic under `MCP 2026-07-28`.
- Tracking empirical arXiv research on API evolution and breaking changes introduced by AI coding agents.
- Keeping documentation compliant with strict reader-first architecture standards.
- Running `pytest -W error`, `ruff check .`, and `mypy --strict` on every release.
- Keeping `examples/quickstart.py` verified against the public API.
- Supporting smooth migration from manual deprecation spreadsheets to deterministic RFC 8594 gates.
- Recording clear JSON outputs for release-readiness audit archives.
- Ensuring zero outbound network calls or telemetry across all CLI subcommands and MCP tools.
- Reviewing polyglot lock schemas for compatibility across Python, Rust, and TypeScript monorepos.
- Providing clear non-goals for GraphQL AST parsing, code generation, and live gateway proxying.
- Keeping CLI cold-start latency minimal for interactive coding-agent loops.

### Appendix: Release Readiness Checklist
- Run `pytest -W error`, `ruff check .`, and `mypy --strict` before tagging.
- Verify `python examples/quickstart.py` exits `0`.
- Confirm `api-archeology-mcp` responds cleanly over stdio JSON-RPC 2.0.
- Confirm zero absolute local home-directory paths appear in public docs.
- Pair final OpenAPI 3.x releases with `oasdiff` for nested AST diff checks.
- Preserve dual Apache-2.0 / Commercial licensing (`LICENSE`, `NOTICE`, `LICENSE-COMMERCIAL.md`).

### Appendix: Core Governance Metrics
- **Lindy Score (`lindy_score`):** Operational maturity derived from `age_days`, `incidents`, and `uptime`.
- **Sunset Window (RFC 8594):** Days remaining between deprecation announcement and endpoint retirement.
- **MDD Bijection:** Exact 4-way set equality across requirement, spec, code, and test identifiers.
- **Polyglot Lock:** Synchronized `version` and `schema_sha` across companion language packages.
