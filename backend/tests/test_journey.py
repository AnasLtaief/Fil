"""The core feature end to end: concern -> suggestion -> human decision -> referral -> follow-up -> outcome."""
from datetime import date, timedelta


def test_full_case_journey(client, as_role):
    teacher, advisor = as_role("teacher"), as_role("advisor")
    students = client.get("/api/students", headers=teacher).json()
    s = students[0]

    # 1. Teacher reports a concern
    r = client.post("/api/concerns", headers=teacher, json={
        "student_id": s["id"], "description": "Missed several sessions and failed the mid-term.",
        "tags": ["disengagement"], "absences_30d": 5, "grade_change": -4, "missed_deadlines": 0,
    })
    assert r.status_code == 201
    case_id = r.json()["id"]

    # 2. The engine suggested, explained, and did NOT move the case
    case = client.get(f"/api/cases/{case_id}", headers=advisor).json()
    assert case["status"] == "new"
    sug = case["suggestion"]
    assert sug["category"] == "academic" and sug["urgency"] == "high"
    assert {t["rule"] for t in sug["trace"]} >= {"R1", "R2", "R4"}

    # 3. No referral before a human decision
    assert client.post(f"/api/cases/{case_id}/referral", headers=advisor,
                       json={"resource_id": 1, "reason": "x" * 5}).status_code == 409

    # 4. Rejecting needs a reason
    assert client.post(f"/api/cases/{case_id}/decision", headers=advisor,
                       json={"verdict": "rejected"}).status_code == 422
    r = client.post(f"/api/cases/{case_id}/decision", headers=advisor, json={"verdict": "accepted"})
    assert r.json()["status"] == "in_review" and r.json()["owner"]["name"] == "Sarra Mansouri"

    # 5. Assess, refer, follow up
    r = client.post(f"/api/cases/{case_id}/assessment", headers=advisor,
                    json={"notes": "Prerequisite gaps.", "category": "academic", "urgency": "high"})
    assert r.json()["status"] == "assessed"
    tutoring = next(x for x in client.get("/api/resources", headers=advisor).json() if x["code"] == "tutoring")
    r = client.post(f"/api/cases/{case_id}/referral", headers=advisor,
                    json={"resource_id": tutoring["id"], "reason": "Targeted tutoring."})
    assert r.json()["status"] == "referred"

    staff = client.get("/api/staff", headers=advisor).json()
    nour = next(u for u in staff if u["name"] == "Nour Belhaj")
    soon = (date.today() + timedelta(days=7)).isoformat()
    assert client.post(f"/api/cases/{case_id}/follow-up", headers=advisor,
                       json={"next_review_date": soon, "actions": []}).status_code == 422
    r = client.post(f"/api/cases/{case_id}/follow-up", headers=advisor, json={
        "next_review_date": soon,
        "actions": [{"description": "Check attendance", "owner_id": nour["id"], "due_date": soon}],
    })
    assert r.json()["status"] == "in_follow_up"

    # 6. The teacher completes their action
    mine = client.get("/api/actions/mine", headers=teacher).json()
    action = next(a for a in mine if a["case_id"] == case_id)
    r = client.patch(f"/api/actions/{action['id']}", headers=teacher, json={"status": "done", "comment": "Seen."})
    assert r.json()["status"] == "done"

    # 7. Close with an outcome, then reopen
    r = client.post(f"/api/cases/{case_id}/outcome", headers=advisor,
                    json={"result": "resolved", "note": "Back on track."})
    assert r.json()["status"] == "closed"
    r = client.post(f"/api/cases/{case_id}/reopen", headers=advisor, json={"reason": "New absences."})
    assert r.json()["status"] == "in_review"

    # 8. The timeline recorded every step, newest first
    types = [e["type"] for e in r.json()["timeline"]]
    for t in ("created", "suggestion_generated", "decision_recorded", "assessed", "referred",
              "action_created", "action_completed", "outcome_recorded", "reopened"):
        assert t in types
    assert types[0] in ("status_changed", "reopened")


def test_student_request_needs_consent(client, as_role):
    student = as_role("student")
    body = {"category": "academic", "description": "I need help with algorithms.", "urgency": "medium"}
    assert client.post("/api/requests", headers=student, json=body | {"consent": False}).status_code == 422
    r = client.post("/api/requests", headers=student, json=body | {"consent": True})
    assert r.status_code == 201
    refs = [i["reference"] for i in client.get("/api/requests/mine", headers=student).json()]
    assert r.json()["reference"] in refs


def test_rule_change_adds_a_version(client, as_role):
    admin = as_role("admin")
    r = client.patch("/api/admin/rules/R1", headers=admin, json={"active": False})
    assert r.json() == r.json() | {"code": "R1", "version": 2, "active": False}
    audit = client.get("/api/admin/audit", headers=admin).json()
    assert audit[0]["action"] == "rule_disabled"


def test_reset_demo_in_french(client, as_role):
    r = client.post("/api/admin/reset-demo", headers=as_role("admin"), json={"language": "fr"})
    assert r.json()["language"] == "fr"
    cases = client.get("/api/cases", headers=as_role("advisor")).json()
    detail = client.get(f"/api/cases/{cases[0]['id']}", headers=as_role("advisor")).json()
    assert any(ch in detail["description"] for ch in "éèàçô") or "l'" in detail["description"]
