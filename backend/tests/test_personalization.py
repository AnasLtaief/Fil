"""Per-user adaptation: preferences, role home pages, notifications, feedback, workload, reassignment."""
from datetime import date, timedelta


def test_preferences_roundtrip_and_roles(client, as_role):
    student, advisor = as_role("student"), as_role("advisor")
    assert client.get("/api/me/preferences", headers=student).json()["preferred_channel"] is None

    r = client.patch("/api/me/preferences", headers=student, json={
        "language": "fr", "text_size": "large", "high_contrast": True,
        "preferred_channel": "phone", "preferred_time": "morning"})
    assert r.status_code == 200 and r.json()["preferred_channel"] == "phone"
    assert client.get("/api/auth/me", headers=student).json()["preferences"]["text_size"] == "large"

    # Language can be cleared again
    assert client.patch("/api/me/preferences", headers=student, json={"language": None}).json()["language"] is None
    # Bad values and the wrong role are refused
    assert client.patch("/api/me/preferences", headers=student, json={"text_size": "huge"}).status_code == 422
    assert client.patch("/api/me/preferences", headers=student, json={"preferred_channel": "pigeon"}).status_code == 422
    assert client.patch("/api/me/preferences", headers=advisor, json={"preferred_channel": "email"}).status_code == 403
    assert client.patch("/api/me/preferences", headers=advisor, json={"high_contrast": True}).status_code == 200


def test_advisor_sees_student_contact_preference(client, as_role):
    student, advisor = as_role("student"), as_role("advisor")
    client.patch("/api/me/preferences", headers=student, json={"preferred_channel": "in_person",
                                                               "preferred_time": "afternoon"})
    mine = client.get("/api/requests/mine", headers=student).json()
    cases = client.get("/api/cases", headers=advisor).json()
    case = next(c for c in cases if c["student"]["pseudonym"] == "S-07" and c["status"] == "in_follow_up")
    detail = client.get(f"/api/cases/{case['id']}", headers=advisor).json()
    assert detail["student_contact"] == {"channel": "in_person", "time": "afternoon"}
    assert mine  # the student's own list does not expose it back through other roles
    assert "student_contact" not in str(mine)


def test_home_page_per_role(client, as_role):
    s = client.get("/api/home", headers=as_role("student")).json()
    assert s["role"] == "student" and s["next_step"]["kind"] == "follow_up" and s["next_step"]["date"]
    assert s["contact_set"] is False

    t = client.get("/api/home", headers=as_role("teacher")).json()
    assert t["role"] == "teacher" and t["actions_open"] >= 1 and t["next_action"]["description"]

    a = client.get("/api/home", headers=as_role("advisor")).json()
    assert a["role"] == "advisor" and a["to_decide"] >= 1 and 0 < len(a["focus"]) <= 5

    ad = client.get("/api/home", headers=as_role("admin")).json()
    assert ad["role"] == "admin" and ad["cases_total"] == 32


def test_advisor_home_hides_sensitive_from_standard_advisor(client, as_role):
    sens = client.get("/api/home", headers=as_role("advisor")).json()
    std = client.get("/api/home", headers=as_role("advisor2")).json()
    assert sens["to_decide"] > std["to_decide"]
    assert all(not i["sensitive"] for i in std["focus"])


def test_notifications_flow(client, as_role):
    teacher, advisor, student = as_role("teacher"), as_role("advisor"), as_role("student")
    base = client.get("/api/notifications", headers=advisor).json()["unread"]

    s = client.get("/api/students", headers=teacher).json()[0]
    r = client.post("/api/concerns", headers=teacher, json={
        "student_id": s["id"], "description": "Missed several sessions recently.", "tags": [],
        "absences_30d": 5, "grade_change": -4, "missed_deadlines": 0})
    case_id = r.json()["id"]
    notes = client.get("/api/notifications", headers=advisor).json()
    assert notes["unread"] == base + 1 and notes["items"][0]["type"] == "case_new"
    # nobody is notified about their own action
    assert client.get("/api/notifications", headers=teacher).json()["items"][0]["type"] != "case_new"

    # Decision notifies the reporting teacher
    before = client.get("/api/notifications", headers=teacher).json()["unread"]
    client.post(f"/api/cases/{case_id}/decision", headers=advisor, json={"verdict": "accepted"})
    after = client.get("/api/notifications", headers=teacher).json()
    assert after["unread"] == before + 1 and after["items"][0]["type"] == "concern_update"

    # Marking read works, and only on your own notifications
    first = after["items"][0]
    assert client.post(f"/api/notifications/{first['id']}/read", headers=advisor).status_code == 404
    assert client.post(f"/api/notifications/{first['id']}/read", headers=teacher).status_code == 200
    assert client.post("/api/notifications/read", headers=teacher).json()["unread"] == 0
    assert client.get("/api/notifications", headers=teacher).json()["unread"] == 0

    # The student has a feedback request waiting for the closed request
    kinds = {n["type"] for n in client.get("/api/notifications", headers=student).json()["items"]}
    assert "feedback_request" in kinds


def test_notifications_do_not_leak_sensitive_cases(client, as_role):
    std = client.get("/api/notifications", headers=as_role("advisor2")).json()["items"]
    sens_cases = {c["id"] for c in client.get("/api/cases", headers=as_role("advisor")).json() if c["sensitive"]}
    assert not any(n["case_id"] in sens_cases and n["type"] == "case_new" for n in std)


def test_action_assignment_notifies_owner(client, as_role):
    advisor, teacher = as_role("advisor"), as_role("teacher")
    case = next(c for c in client.get("/api/cases?status=assessed", headers=advisor).json())
    nour = next(u for u in client.get("/api/staff", headers=advisor).json() if u["name"] == "Nour Belhaj")
    before = client.get("/api/notifications", headers=teacher).json()["unread"]
    soon = (date.today() + timedelta(days=5)).isoformat()
    r = client.post(f"/api/cases/{case['id']}/actions", headers=advisor,
                    json={"description": "Check in next week", "owner_id": nour["id"], "due_date": soon})
    assert r.status_code == 201
    after = client.get("/api/notifications", headers=teacher).json()
    assert after["unread"] == before + 1 and after["items"][0]["type"] == "action_assigned"


def test_review_due_notice_created_once(client, as_role):
    advisor = as_role("advisor")
    first = client.get("/api/notifications", headers=advisor).json()
    due = [n for n in first["items"] if n["type"] == "review_due"]
    assert due, "the demo has an overdue review owned by the first advisor"
    again = client.get("/api/notifications", headers=advisor).json()
    assert len([n for n in again["items"] if n["type"] == "review_due"]) == len(due)


def test_feedback_only_after_closure_once(client, as_role):
    student, advisor = as_role("student"), as_role("advisor")
    mine = client.get("/api/requests/mine", headers=student).json()
    closed = next(m for m in mine if m["status"] == "closed")
    open_ = next(m for m in mine if m["status"] != "closed")
    assert closed["rating"] is None

    assert client.post(f"/api/requests/{open_['reference']}/feedback", headers=student,
                       json={"rating": 4}).status_code == 409
    assert client.post(f"/api/requests/{closed['reference']}/feedback", headers=student,
                       json={"rating": 9}).status_code == 422
    r = client.post(f"/api/requests/{closed['reference']}/feedback", headers=student,
                    json={"rating": 5, "comment": "Clear and quick."})
    assert r.status_code == 201
    assert client.post(f"/api/requests/{closed['reference']}/feedback", headers=student,
                       json={"rating": 1}).status_code == 409

    # The advisor sees it on the case, and the timeline records it without the comment
    case = next(c for c in client.get("/api/cases", headers=advisor).json() if c["reference"] == closed["reference"])
    detail = client.get(f"/api/cases/{case['id']}", headers=advisor).json()
    assert detail["feedback"]["rating"] == 5 and detail["feedback"]["comment"] == "Clear and quick."
    event = next(e for e in detail["timeline"] if e["type"] == "feedback_received")
    assert "comment" not in event["payload"]

    # Another student cannot rate this case; teachers cannot rate at all
    other = client.post("/api/auth/login", json={"email": "s02@fil.example", "password": "demo1234"}).json()["token"]
    assert client.post(f"/api/requests/{closed['reference']}/feedback", headers={"Authorization": f"Bearer {other}"},
                       json={"rating": 1}).status_code in (404, 409)
    assert client.post(f"/api/requests/{closed['reference']}/feedback", headers=as_role("teacher"),
                       json={"rating": 1}).status_code == 403


def test_dashboard_feedback_is_aggregated_and_masked(client, as_role):
    d = client.get("/api/dashboard", headers=as_role("admin")).json()["feedback"]
    assert d["hidden"] is False and d["count"] == 5 and 1 <= d["average"] <= 5


def test_workload_and_reassign(client, as_role):
    advisor, advisor2 = as_role("advisor"), as_role("advisor2")
    w = client.get("/api/workload", headers=advisor).json()
    assert {a["advisor"]["name"] for a in w["advisors"]} == {"Sarra Mansouri", "Hedi Triki"}
    assert sum(a["open_cases"] for a in w["advisors"]) > 0
    assert client.get("/api/workload", headers=as_role("teacher")).status_code == 403

    # A standard advisor's counts exclude sensitive cases they cannot see
    w2 = client.get("/api/workload", headers=advisor2).json()
    total_all = sum(a["open_cases"] for a in w["advisors"]) + len(w["unassigned"])
    total_std = sum(a["open_cases"] for a in w2["advisors"]) + len(w2["unassigned"])
    assert total_std < total_all

    # Reassign a non-sensitive case owned by Sarra to Hedi
    mine = [c for c in client.get("/api/cases?mine=true", headers=advisor).json()
            if c["status"] != "closed" and not c["sensitive"]]
    case = mine[0]
    hedi = next(a["advisor"]["id"] for a in w["advisors"] if a["advisor"]["name"] == "Hedi Triki")
    r = client.post(f"/api/cases/{case['id']}/reassign", headers=advisor, json={"owner_id": hedi})
    assert r.status_code == 200 and r.json()["owner"]["name"] == "Hedi Triki"
    assert r.json()["timeline"][0]["type"] == "reassigned"
    assert client.post(f"/api/cases/{case['id']}/reassign", headers=advisor, json={"owner_id": hedi}).status_code == 409
    kinds = [n["type"] for n in client.get("/api/notifications", headers=advisor2).json()["items"]]
    assert "case_assigned" in kinds


def test_reassign_rules(client, as_role):
    advisor = as_role("advisor")
    sens = next(c for c in client.get("/api/cases", headers=advisor).json() if c["sensitive"] and c["status"] != "closed")
    w = client.get("/api/workload", headers=advisor).json()
    hedi = next(a["advisor"]["id"] for a in w["advisors"] if a["advisor"]["name"] == "Hedi Triki")
    # A sensitive case cannot go to an advisor without sensitive access
    assert client.post(f"/api/cases/{sens['id']}/reassign", headers=advisor, json={"owner_id": hedi}).status_code == 422
    # Closed cases cannot be reassigned; non-advisors cannot be owners
    closed = next(c for c in client.get("/api/cases?status=closed", headers=advisor).json())
    assert client.post(f"/api/cases/{closed['id']}/reassign", headers=advisor, json={"owner_id": hedi}).status_code == 409
    teacher_id = next(u["id"] for u in client.get("/api/staff", headers=advisor).json() if u["role"] == "teacher")
    open_case = next(c for c in client.get("/api/cases", headers=advisor).json()
                     if c["status"] != "closed" and not c["sensitive"])
    assert client.post(f"/api/cases/{open_case['id']}/reassign", headers=advisor,
                       json={"owner_id": teacher_id}).status_code == 422
    assert client.post(f"/api/cases/{open_case['id']}/reassign", headers=as_role("teacher"),
                       json={"owner_id": hedi}).status_code == 403


def test_student_belongs_to_a_class(client, as_role):
    """A student belongs to a class: a study level, a specialty and a group."""
    rows = client.get("/api/students", headers=as_role("teacher")).json()
    assert rows and all(r["level"] and r["program"] and r["class_group"] in ("1", "2") for r in rows)
    classes = {(r["level"], r["program"], r["class_group"]) for r in rows}
    assert len(classes) >= 2
