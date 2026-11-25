import uuid

SUB_PAYLOAD = {
    "service_name": "TestFlix",
    "amount": 499.0,
    "currency": "INR",
    "billing_cycle": "monthly",
    "start_date": "2026-11-01",
    "payment_method": "Card",
}


def _create(client, auth, **overrides):
    payload = {**SUB_PAYLOAD, **overrides}
    r = client.post("/api/subscriptions", json=payload, headers=auth)
    assert r.status_code == 201, r.text
    return r.json()


def test_create_subscription_auto_renewal(client, auth):
    sub = _create(client, auth, service_name=f"Auto-{uuid.uuid4().hex[:6]}")
    assert sub["renewal_date"] == "2026-12-01"
    assert sub["status"] == "active"
    assert sub["user_id"] is not None


def test_list_subscriptions(client, auth):
    _create(client, auth, service_name=f"List-{uuid.uuid4().hex[:6]}")
    r = client.get("/api/subscriptions", headers=auth)
    assert r.status_code == 200
    assert r.json()["total"] >= 1


def test_search_subscriptions(client, auth):
    name = f"Searchable-{uuid.uuid4().hex[:6]}"
    _create(client, auth, service_name=name)
    r = client.get("/api/subscriptions", params={"search": name[:10]}, headers=auth)
    names = [i["service_name"] for i in r.json()["items"]]
    assert name in names


def test_update_subscription(client, auth):
    sub = _create(client, auth)
    r = client.put(f"/api/subscriptions/{sub['id']}", json={"status": "paused", "amount": 599.0}, headers=auth)
    assert r.status_code == 200
    assert r.json()["status"] == "paused"
    assert float(r.json()["amount"]) == 599.0


def test_delete_subscription(client, auth):
    sub = _create(client, auth)
    r = client.delete(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 204
    assert client.get(f"/api/subscriptions/{sub['id']}", headers=auth).status_code == 404


def test_subscription_isolation(client, auth, other_auth):
    sub = _create(client, auth)
    assert client.get(f"/api/subscriptions/{sub['id']}", headers=other_auth).status_code == 404
    assert client.put(f"/api/subscriptions/{sub['id']}", json={"status": "paused"}, headers=other_auth).status_code == 404
    assert client.delete(f"/api/subscriptions/{sub['id']}", headers=other_auth).status_code == 404


def test_categories_endpoint(client, auth):
    r = client.get("/api/categories", headers=auth)
    assert r.status_code == 200
    names = [c["name"] for c in r.json()]
    assert "Entertainment" in names


def test_create_subscription_unauthorized(client):
    r = client.post("/api/subscriptions", json=SUB_PAYLOAD)
    assert r.status_code == 401


def test_invalid_billing_cycle(client, auth):
    r = client.post("/api/subscriptions", json={**SUB_PAYLOAD, "billing_cycle": "daily"}, headers=auth)
    assert r.status_code == 422
