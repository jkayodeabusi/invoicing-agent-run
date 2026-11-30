from invoicing import mailer

from conftest import login


def test_list_shows_only_own_organization(client):
    headers = login(client, "bob@globex.example", "bob-demo-pass")
    ids = [inv["id"] for inv in client.get("/invoices", headers=headers).json()]
    assert ids == ["INV-2001", "INV-2002"]


def test_wrong_password_is_rejected(client):
    r = client.post("/auth/login", auth=("alice@acme.example", "wrong"))
    assert r.status_code == 401


def test_password_reset_flow(client):
    client.post("/auth/password-reset/request", json={"email": "alice@acme.example"})
    token = mailer.OUTBOX[-1]["body"].split(": ")[1]
    r = client.post("/auth/password-reset/confirm", json={"token": token, "new_password": "a-new-pass"})
    assert r.status_code == 200
    assert client.post("/auth/login", auth=("alice@acme.example", "a-new-pass")).status_code == 200
    assert client.post("/auth/login", auth=("alice@acme.example", "alice-demo-pass")).status_code == 401


def test_reset_token_works_only_once(client):
    client.post("/auth/password-reset/request", json={"email": "alice@acme.example"})
    token = mailer.OUTBOX[-1]["body"].split(": ")[1]
    body = {"token": token, "new_password": "a-new-pass"}
    assert client.post("/auth/password-reset/confirm", json=body).status_code == 200
    assert client.post("/auth/password-reset/confirm", json=body).status_code == 400


def test_invoice_view_escapes_html(client):
    headers = login(client, "alice@acme.example", "alice-demo-pass")
    client.patch("/invoices/INV-1001", headers=headers, json={"notes": "<script>alert(1)</script>"})
    page = client.get("/invoices/INV-1001/view", headers=headers).text
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page
