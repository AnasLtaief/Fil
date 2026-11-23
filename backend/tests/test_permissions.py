"""Section 6 permission matrix, enforced by the API (not only the screens)."""
import pytest


def test_unauthenticated_is_rejected(client):
    assert client.get("/api/cases").status_code == 401


@pytest.mark.parametrize("who,path,expected", [
    ("student", "/api/cases", 403),
    ("teacher", "/api/cases", 403),
    ("admin", "/api/cases", 403),          # admin sees counts only, never cases
    ("advisor", "/api/cases", 200),
    ("student", "/api/dashboard", 403),
    ("teacher", "/api/dashboard", 403),
    ("admin", "/api/dashboard", 200),
    ("teacher", "/api/admin/rules", 403),
    ("advisor", "/api/admin/rules", 403),
    ("admin", "/api/admin/rules", 200),
    ("student", "/api/students", 403),
    ("teacher", "/api/requests/mine", 403),
])
def test_role_access(client, as_role, who, path, expected):
    assert client.get(path, headers=as_role(who)).status_code == expected


def test_sensitive_cases_hidden_from_standard_advisor(client, as_role):
    sensitive = [c for c in client.get("/api/cases", headers=as_role("advisor")).json() if c["sensitive"]]
    assert sensitive, "seed data should contain sensitive cases"
    visible_to_other = {c["id"] for c in client.get("/api/cases", headers=as_role("advisor2")).json()}
    for c in sensitive:
        if c["owner"] and c["owner"]["name"] == "Hedi Triki":
            continue
        assert c["id"] not in visible_to_other
        assert client.get(f"/api/cases/{c['id']}", headers=as_role("advisor2")).status_code == 404


def test_student_view_has_no_staff_notes(client, as_role):
    items = client.get("/api/requests/mine", headers=as_role("student")).json()
    assert items
    forbidden = {"description", "suggestion", "assessments", "timeline", "owner", "urgency"}
    for item in items:
        assert not forbidden & set(item)


def test_teacher_sees_status_only(client, as_role):
    items = client.get("/api/concerns/mine", headers=as_role("teacher")).json()
    assert items and set(items[0]) == {"reference", "student", "status", "created_at"}


def test_dashboard_hides_small_groups(client, as_role):
    d = client.get("/api/dashboard", headers=as_role("admin")).json()
    for cell in list(d["by_category"].values()) + list(d["by_status"].values()):
        if cell["hidden"]:
            assert cell["count"] is None
        else:
            assert cell["count"] == 0 or cell["count"] >= d["min_group_size"]
    assert "reference" not in str(d) and "S-0" not in str(d)
