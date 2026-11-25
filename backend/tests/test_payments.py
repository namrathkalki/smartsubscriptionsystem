import uuid


def _sub(client, auth):
    r = client.post("/api/subscriptions", json={
        "service_name": f"PaySub-{uuid.uuid4().hex[:6]}",
        "amount": 199.0,
        "currency": "INR",
        "billing_cycle": "monthly",
        "start_date": "2026-11-01",
    }, headers=auth)
    assert r.status_code == 201
    return r.json()


def test_create_payment(client, auth):
    sub = _sub(client, auth)
    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "payment_method": "UPI",
        "status": "paid",
        "transaction_reference": "REF1",
    }, headers=auth)
    assert r.status_code == 201
    assert r.json()["subscription"]["service_name"] == sub["service_name"]


def test_list_payments(client, auth):
    r = client.get("/api/payments", headers=auth)
    assert r.status_code == 200
    assert r.json()["total"] >= 1


def test_payment_for_foreign_subscription(client, auth, other_auth):
    sub = _sub(client, auth)
    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 100.0,
        "payment_date": "2026-11-01",
    }, headers=other_auth)
    assert r.status_code == 404


def test_monthly_summary(client, auth):
    sub = _sub(client, auth)
    client.post("/api/payments", json={
        "subscription_id": sub["id"], "amount": 50.0,
        "payment_date": "2026-10-15", "status": "paid",
    }, headers=auth)
    r = client.get("/api/payments/summary/monthly", headers=auth)
    assert r.status_code == 200
    assert any(item["month"] == "2026-10" for item in r.json())


def test_payments_require_auth(client):
    assert client.get("/api/payments").status_code == 401
    assert client.post("/api/payments", json={}).status_code == 401
