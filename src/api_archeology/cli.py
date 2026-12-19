"""Zero-dependency CLI for api-archeology."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .engine import (
    check_mdd_bijective_lint,
    check_polyglot_lock,
    diff_api_schema,
    score_veteran_stability,
    validate_sunset_headers,
)
from .license_guard import verify_license_token


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="api-archeology",
        description="Veteran-API stability/sunset/schema-diff, MDD Linter, and Polyglot Lock.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_stab = sub.add_parser("stability", help="Score legacy API endpoint stability.")
    p_stab.add_argument("--age-days", type=int, required=True)
    p_stab.add_argument("--incidents", type=int, default=0)
    p_stab.add_argument("--uptime", type=float, default=0.999)

    p_sun = sub.add_parser("sunset", help="Validate RFC 8594 Deprecation/Sunset headers.")
    p_sun.add_argument("--headers", required=True, help="JSON object of response headers.")
    p_sun.add_argument("--now-date", default=None)
    p_sun.add_argument("--min-notice-days", type=int, default=30)

    p_diff = sub.add_parser("schema-diff", help="Detect breaking schema changes.")
    p_diff.add_argument("--old", required=True, help="JSON object of old field->type.")
    p_diff.add_argument("--new", required=True, help="JSON object of new field->type.")

    p_mdd = sub.add_parser("mdd-lint", help="Check spec->plan->test->code bijective invariant.")
    p_mdd.add_argument("--spec", required=True, help="JSON array of spec IDs.")
    p_mdd.add_argument("--plan", required=True, help="JSON array of plan IDs.")
    p_mdd.add_argument("--tests", required=True, help="JSON array of test IDs.")
    p_mdd.add_argument("--code", required=True, help="JSON array of code IDs.")

    p_lock = sub.add_parser(
        "polyglot-lock", help="Verify cross-language version and schema parity."
    )
    p_lock.add_argument(
        "--manifests", required=True, help="JSON array of {lang, version, schema_sha}."
    )

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or commercial license token."
    )
    p_lic.add_argument("--token", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    payload: dict[str, Any]
    exit_code = 0

    if args.command == "stability":
        payload = score_veteran_stability(
            int(args.age_days), int(args.incidents), float(args.uptime)
        )
    elif args.command == "sunset":
        payload = validate_sunset_headers(
            dict(json.loads(args.headers)),
            now_date=args.now_date,
            min_notice_days=int(args.min_notice_days),
        )
        exit_code = 0 if payload["passed"] else 1
    elif args.command == "schema-diff":
        payload = diff_api_schema(dict(json.loads(args.old)), dict(json.loads(args.new)))
        exit_code = 1 if payload["breaking"] else 0
    elif args.command == "mdd-lint":
        payload = check_mdd_bijective_lint(
            list(json.loads(args.spec)),
            list(json.loads(args.plan)),
            list(json.loads(args.tests)),
            list(json.loads(args.code)),
        )
        exit_code = 0 if payload["passed"] else 1
    elif args.command == "polyglot-lock":
        payload = check_polyglot_lock(list(json.loads(args.manifests)))
        exit_code = 0 if payload["locked"] else 1
    elif args.command == "verify-license":
        payload = verify_license_token(args.token)
        exit_code = 0 if payload["valid"] else 1
    else:  # pragma: no cover
        parser.error(f"Unknown command: {args.command}")
        return 2

    sys.stdout.write(json.dumps(payload, indent=2) + "\n")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
