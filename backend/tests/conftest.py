import os
import tempfile

# Use a throwaway SQLite database for tests, set before the app is imported.
_db = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_db}")
os.environ["SEED_ON_START"] = "false"
os.environ["STATIC_DIR"] = "/nonexistent"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.seed.data import reset_and_seed  # noqa: E402


@pytest.fixture()
def client():
    reset_and_seed("en")
    with TestClient(app) as c:
        yield c


def login(client, who: str) -> dict:
    r = client.post("/api/auth/login", json={"email": f"{who}@fil.example", "password": "demo1234"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture()
def as_role(client):
    return lambda who: login(client, who)
