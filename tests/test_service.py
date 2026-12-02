from invoicing import mailer

from conftest import login


def test_list_shows_only_own_organization(client):
    headers = login(client, "bob@globex.example", "bob-demo-pass")
    ids = [inv["id"] for inv in client.get("/invoices", headers=headers).json()]
    assert ids == ["INV-2001", "INV-2002"]


def test_get_invoice_by_id(client):
    headers = login(client, "alice@acme.example", "alice-demo-pass")
    r = client.get("/invoices/INV-1001", headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == "INV-1001"
    assert body["organization"] == {"id": "acme", "name": "Acme Ltd"}
    assert body["amount"] == "12,400.00"


def test_get_invoice_from_other_organization_is_not_found(client):
    headers = login(client, "bob@globex.example", "bob-demo-pass")
    other_org = client.get("/invoices/INV-1001", headers=headers)
    missing = client.get("/invoices/INV-9999", headers=headers)
    assert other_org.status_code == missing.status_code == 404
    assert other_org.json() == missing.json()


def test_get_invoice_requires_login(client):
    assert client.get("/invoices/INV-1001").status_code == 401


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
