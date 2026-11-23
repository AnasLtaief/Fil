"""Default rule set (cahier des charges, section 8).

THE THRESHOLDS ARE PLACEHOLDERS. They must be confirmed with a student-support
professional before any real use. Rules are stored in the database as data; this
file only provides the initial version loaded with the demo data.

Condition format
----------------
"when": {"any": [...]} or {"all": [...]}, each item one of:
    {"field": "absences_30d", "op": "gte", "value": 4}
    {"field": "category", "op": "eq", "value": "wellbeing"}
    {"field": "tags", "op": "contains", "value": "personal_difficulty"}
    {"rules": ["R1", "R2"]}          # true when all listed rules matched (second pass)

Effects (all optional)
----------------------
"suggest": {"category": ..., "resource_type": ...}
"urgency": "low" | "medium" | "high"     # urgency proposed by this rule
"urgency_if_self_high": "high"           # stronger urgency when the student marked the request urgent
"raise_urgency": 1                       # raise the final urgency by n levels
"flags": ["sensitive", "repeat", "priority_review"]
"""

DEFAULT_RULES = [
    {
        "code": "R1",
        "when": {"all": [{"field": "absences_30d", "op": "gte", "value": 4}]},
        "suggest": {"category": "attendance", "resource_type": "advisor_meeting"},
        "urgency": "medium",
    },
    {
        "code": "R2",
        "when": {"all": [{"field": "grade_change", "op": "lte", "value": -3}]},
        "suggest": {"category": "academic", "resource_type": "tutoring"},
        "urgency": "medium",
    },
    {
        "code": "R3",
        "when": {"all": [{"field": "missed_deadlines", "op": "gte", "value": 3}]},
        "suggest": {"category": "study_methods", "resource_type": "coaching"},
        "urgency": "medium",
    },
    {
        "code": "R4",
        "when": {"all": [{"rules": ["R1", "R2"]}]},
        "urgency": "high",
        "flags": ["priority_review"],
    },
    {
        "code": "R5",
        "when": {
            "any": [
                {"field": "category", "op": "eq", "value": "wellbeing"},
                {"field": "tags", "op": "contains", "value": "personal_difficulty"},
            ]
        },
        "suggest": {"category": "wellbeing", "resource_type": "counselling"},
        "urgency": "medium",
        "urgency_if_self_high": "high",
        "flags": ["sensitive"],
    },
    {
        "code": "R6",
        "when": {
            "any": [
                {"field": "category", "op": "eq", "value": "administrative"},
                {"field": "tags", "op": "contains", "value": "financial_concern"},
            ]
        },
        "suggest": {"category": "administrative", "resource_type": "admin_office"},
        "urgency": "low",
    },
    {
        "code": "R7",
        "when": {
            "any": [
                {"field": "category", "op": "eq", "value": "orientation"},
                {"field": "tags", "op": "contains", "value": "career_doubt"},
            ]
        },
        "suggest": {"category": "orientation", "resource_type": "professional_relations"},
        "urgency": "low",
    },
    {
        "code": "R8",
        "when": {"all": [{"field": "cases_90d", "op": "gte", "value": 2}]},
        "raise_urgency": 1,
        "flags": ["repeat"],
    },
    {
        "code": "R9",
        "when": {"all": [{"field": "self_urgency", "op": "eq", "value": "high"}]},
        "urgency": "medium",
        "flags": ["top_of_worklist"],
    },
    {
        # Requested categories with no indicator rule still deserve a sensible default.
        "code": "R10",
        "when": {
            "any": [
                {"field": "category", "op": "eq", "value": "academic"},
                {"field": "category", "op": "eq", "value": "attendance"},
                {"field": "category", "op": "eq", "value": "study_methods"},
            ]
        },
        "suggest": {"category": "@category", "resource_type": "@default_resource"},
        "urgency": "low",
    },
]
