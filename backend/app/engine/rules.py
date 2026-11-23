"""Explainable rule-based suggestion engine.

A pure function: the same inputs and rules always give the same output.
It never changes a case. It only returns a suggestion and the trace that
explains it; a human advisor decides what happens next.
"""
from __future__ import annotations

from dataclasses import dataclass, field

URGENCY_ORDER = ["low", "medium", "high"]

# When several categories match, the main suggestion follows this order.
CATEGORY_PRIORITY = ["wellbeing", "academic", "attendance", "study_methods", "administrative", "orientation"]

DEFAULT_RESOURCE = {
    "wellbeing": "counselling",
    "academic": "tutoring",
    "attendance": "advisor_meeting",
    "study_methods": "coaching",
    "administrative": "admin_office",
    "orientation": "professional_relations",
}

INPUT_FIELDS = (
    "category",
    "self_urgency",
    "absences_30d",
    "grade_change",
    "missed_deadlines",
    "tags",
    "cases_90d",
    "source",
)


@dataclass
class SuggestionResult:
    category: str | None
    resource_type: str | None
    urgency: str
    secondary: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    trace: list[dict] = field(default_factory=list)
    manual_review: bool = False


def _max_urgency(a: str, b: str) -> str:
    return a if URGENCY_ORDER.index(a) >= URGENCY_ORDER.index(b) else b


def _raise(urgency: str, levels: int) -> str:
    return URGENCY_ORDER[min(URGENCY_ORDER.index(urgency) + levels, len(URGENCY_ORDER) - 1)]


def _check(cond: dict, inputs: dict, matched: set[str]) -> tuple[bool, list[dict]]:
    """Evaluate one condition. Returns (result, facts that explain it)."""
    if "rules" in cond:
        needed = cond["rules"]
        return all(code in matched for code in needed), [{"kind": "rules", "rules": needed}]

    name, op, value = cond["field"], cond["op"], cond["value"]
    actual = inputs.get(name)
    if op == "gte":
        ok = actual is not None and actual >= value
    elif op == "lte":
        ok = actual is not None and actual <= value
    elif op == "eq":
        ok = actual == value
    elif op == "contains":
        ok = value in (actual or [])
    else:
        raise ValueError(f"Unknown operator: {op}")
    return ok, [{"kind": "field", "field": name, "op": op, "threshold": value, "actual": actual}]


def _matches(when: dict, inputs: dict, matched: set[str]) -> tuple[bool, list[dict]]:
    if "all" in when:
        facts: list[dict] = []
        for cond in when["all"]:
            ok, f = _check(cond, inputs, matched)
            if not ok:
                return False, []
            facts += f
        return True, facts
    if "any" in when:
        facts = []
        for cond in when["any"]:
            ok, f = _check(cond, inputs, matched)
            if ok:
                facts += f
        return bool(facts), facts
    raise ValueError("A rule needs an 'all' or 'any' condition")


def _depends_on_rules(rule: dict) -> bool:
    conds = rule["when"].get("all", []) + rule["when"].get("any", [])
    return any("rules" in c for c in conds)


def evaluate(inputs: dict, rules: list[dict]) -> SuggestionResult:
    """Run the active rules against one case's inputs.

    `inputs` holds the fields in INPUT_FIELDS. `rules` is a list of rule
    definitions (see default_rules.py), already filtered to active ones.
    """
    matched: set[str] = set()
    hits: list[tuple[dict, list[dict]]] = []

    # Pass 1: rules on fields. Pass 2: rules that combine other rules.
    for second_pass in (False, True):
        for rule in rules:
            if _depends_on_rules(rule) != second_pass:
                continue
            ok, facts = _matches(rule["when"], inputs, matched)
            if ok:
                matched.add(rule["code"])
                hits.append((rule, facts))

    if not hits:
        return SuggestionResult(
            category=None,
            resource_type=None,
            urgency="low",
            trace=[{"rule": "R0", "facts": []}],
            manual_review=True,
        )

    suggestions: dict[str, str] = {}
    urgency = "low"
    raise_by = 0
    flags: list[str] = []
    trace: list[dict] = []

    for rule, facts in hits:
        effect: dict = {}
        if "suggest" in rule:
            cat = rule["suggest"]["category"]
            if cat == "@category":
                cat = inputs.get("category")
            res = rule["suggest"].get("resource_type")
            if res == "@default_resource":
                res = DEFAULT_RESOURCE.get(cat)
            if cat:
                suggestions.setdefault(cat, res)
                effect["category"] = cat
                effect["resource_type"] = res
        rule_urgency = rule.get("urgency")
        if rule.get("urgency_if_self_high") and inputs.get("self_urgency") == "high":
            rule_urgency = rule["urgency_if_self_high"]
        if rule_urgency:
            urgency = _max_urgency(urgency, rule_urgency)
            effect["urgency"] = rule_urgency
        if rule.get("raise_urgency"):
            raise_by += rule["raise_urgency"]
            effect["raise_urgency"] = rule["raise_urgency"]
        for flag in rule.get("flags", []):
            if flag not in flags:
                flags.append(flag)
        if rule.get("flags"):
            effect["flags"] = rule["flags"]
        trace.append({"rule": rule["code"], "facts": facts, "effect": effect})

    urgency = _raise(urgency, raise_by)

    ordered = [c for c in CATEGORY_PRIORITY if c in suggestions]
    if not ordered:
        # Only modifier rules matched (for example a repeat request with no category signal).
        return SuggestionResult(
            category=None,
            resource_type=None,
            urgency=urgency,
            flags=flags,
            trace=trace + [{"rule": "R0", "facts": []}],
            manual_review=True,
        )

    main = ordered[0]
    return SuggestionResult(
        category=main,
        resource_type=suggestions[main],
        urgency=urgency,
        secondary=ordered[1:],
        flags=flags,
        trace=trace,
    )
