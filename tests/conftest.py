import os
import tempfile
from pathlib import Path

# Point the app at a throwaway database before it is imported.
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(tempfile.gettempdir()) / "ramspeed-test.db").replace("\\", "/")

import pytest
from fastapi.testclient import TestClient

from invoicing import mailer
from invoicing.main import app
from invoicing.seed import reset_db


@pytest.fixture
def client():
    reset_db()
    mailer.OUTBOX.clear()
    with TestClient(app) as c:
        yield c


def login(client, email, password):
    r = client.post("/auth/login", auth=(email, password))
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}
