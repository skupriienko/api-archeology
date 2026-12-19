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
