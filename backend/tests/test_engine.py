"""The rules engine is a pure function, so every rule can be tested directly."""
from app.engine.default_rules import DEFAULT_RULES
from app.engine.rules import evaluate


def inputs(**kw):
    base = {"category": None, "self_urgency": None, "absences_30d": 0, "grade_change": 0.0,
            "missed_deadlines": 0, "tags": [], "cases_90d": 1, "source": "staff"}
    return base | kw


def codes(result):
    return [t["rule"] for t in result.trace]


def test_no_match_asks_for_manual_review():
    r = evaluate(inputs(), DEFAULT_RULES)
    assert r.manual_review and r.category is None and codes(r) == ["R0"]


def test_absences_suggest_attendance():
    r = evaluate(inputs(absences_30d=6), DEFAULT_RULES)
    assert r.category == "attendance" and r.urgency == "medium" and codes(r) == ["R1"]


def test_threshold_is_inclusive():
    assert evaluate(inputs(absences_30d=4), DEFAULT_RULES).category == "attendance"
    assert evaluate(inputs(absences_30d=3), DEFAULT_RULES).manual_review


def test_combined_signals_raise_urgency_and_academic_wins():
    r = evaluate(inputs(absences_30d=5, grade_change=-4), DEFAULT_RULES)
    assert r.category == "academic"          # academic outranks attendance
    assert r.secondary == ["attendance"]
    assert r.urgency == "high"               # R4
    assert set(codes(r)) == {"R1", "R2", "R4"}


def test_personal_difficulty_is_sensitive_and_wellbeing_first():
    r = evaluate(inputs(tags=["personal_difficulty"], grade_change=-5), DEFAULT_RULES)
    assert r.category == "wellbeing" and "sensitive" in r.flags


def test_self_reported_urgency_raises_wellbeing():
    r = evaluate(inputs(category="wellbeing", self_urgency="high", source="student"), DEFAULT_RULES)
    assert r.urgency == "high" and "top_of_worklist" in r.flags


def test_repeat_request_raises_one_level():
    r = evaluate(inputs(category="administrative", cases_90d=2, source="student"), DEFAULT_RULES)
    assert r.urgency == "medium" and "repeat" in r.flags


def test_every_suggestion_carries_its_facts():
    r = evaluate(inputs(missed_deadlines=3), DEFAULT_RULES)
    fact = r.trace[0]["facts"][0]
    assert fact == {"kind": "field", "field": "missed_deadlines", "op": "gte", "threshold": 3, "actual": 3}


def test_disabled_rule_is_ignored():
    rules = [r for r in DEFAULT_RULES if r["code"] != "R1"]
    assert evaluate(inputs(absences_30d=9), rules).manual_review


def test_same_input_same_output():
    a = evaluate(inputs(absences_30d=5, grade_change=-4), DEFAULT_RULES)
    b = evaluate(inputs(absences_30d=5, grade_change=-4), DEFAULT_RULES)
    assert a == b
