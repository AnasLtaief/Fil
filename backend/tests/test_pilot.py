def test_pilot_evaluation_is_admin_only(client, as_role):
    for who in ("student", "teacher", "advisor"):
        assert client.get("/api/admin/pilot", headers=as_role(who)).status_code == 403
        assert client.post("/api/admin/pilot/snapshots", headers=as_role(who), json={}).status_code == 403


def test_pilot_snapshot_stores_aggregate_measures(client, as_role):
    admin = as_role("admin")
    response = client.post("/api/admin/pilot/snapshots", headers=admin, json={
        "institutional_contacts": 12,
        "sponsor_meetings": 4,
        "approved_demos": 3,
        "staff_onboarded": 8,
        "students_invited": 40,
        "consenting_active_users": 25,
        "context_retrieval_seconds": 18.5,
        "staff_clarity_average": 4.2,
        "student_usefulness_average": 4.6,
        "privacy_access_incidents": 0,
    })
    assert response.status_code == 201
    assert "name" not in response.json()

    data = client.get("/api/admin/pilot", headers=admin).json()
    assert data["latest"]["consenting_active_users"] == 25
    assert data["latest"]["staff_clarity_average"] == 4.2
    assert data["history"][0]["privacy_access_incidents"] == 0
    assert data["operations"]["active_cases"] > 0
    assert 0 <= data["operations"]["owner_rate"] <= 100


def test_pilot_snapshot_rejects_invalid_counts_and_ratings(client, as_role):
    admin = as_role("admin")
    body = {
        "institutional_contacts": 1,
        "sponsor_meetings": 1,
        "approved_demos": 1,
        "staff_onboarded": 1,
        "students_invited": 1,
        "consenting_active_users": 1,
        "privacy_access_incidents": 0,
    }
    assert client.post("/api/admin/pilot/snapshots", headers=admin,
                       json=body | {"students_invited": -1}).status_code == 422
    assert client.post("/api/admin/pilot/snapshots", headers=admin,
                       json=body | {"staff_clarity_average": 6}).status_code == 422
