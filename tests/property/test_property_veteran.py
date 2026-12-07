"""Property-based tests for veteran-api-mdd-archeology."""
from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from veteran_api_mdd_archeology.engine import (
    check_mdd_bijective_lint,
    diff_api_schema,
    score_veteran_stability,
)


@settings(max_examples=15, deadline=None)
@given(
    age1=st.integers(min_value=0, max_value=500),
    delta=st.integers(min_value=0, max_value=500),
)
def test_property_lindy_score_monotonic_with_age(age1: int, delta: int) -> None:
    s1 = score_veteran_stability(age_days=age1, incidents=0, uptime=0.999)
    s2 = score_veteran_stability(age_days=age1 + delta, incidents=0, uptime=0.999)
    assert s2["lindy_score"] >= s1["lindy_score"]


@settings(max_examples=15, deadline=None)
@given(ids=st.lists(st.text(alphabet="ABCDEF0123", min_size=2, max_size=5), min_size=1, max_size=6))
def test_property_mdd_identical_sets_always_pass(ids: list[str]) -> None:
    res = check_mdd_bijective_lint(ids, ids, ids, ids)
    assert res["passed"] is True


@settings(max_examples=15, deadline=None)
@given(keys=st.lists(st.text(alphabet="abcdef", min_size=1, max_size=4), min_size=1, max_size=5, unique=True))
def test_property_identical_schema_is_non_breaking(keys: list[str]) -> None:
    schema = {k: "str" for k in keys}
    res = diff_api_schema(schema, schema)
    assert res["breaking"] is False
