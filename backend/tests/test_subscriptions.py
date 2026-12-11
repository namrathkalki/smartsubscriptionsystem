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


def test_create_subscription_missing_required_fields(client, auth):
    # Missing service_name
    r = client.post("/api/subscriptions", json={"amount": 100.0, "billing_cycle": "monthly", "start_date": "2026-11-01"}, headers=auth)
    assert r.status_code == 422


def test_create_subscription_invalid_amount(client, auth):
    # Negative amount
    r = client.post("/api/subscriptions", json={**SUB_PAYLOAD, "amount": -10.0}, headers=auth)
    assert r.status_code == 422

    # Zero amount
    r = client.post("/api/subscriptions", json={**SUB_PAYLOAD, "amount": 0.0}, headers=auth)
    assert r.status_code == 422


def test_create_subscription_invalid_date(client, auth):
    # Invalid date format
    r = client.post("/api/subscriptions", json={**SUB_PAYLOAD, "start_date": "not-a-date"}, headers=auth)
    assert r.status_code == 422


def test_create_subscription_weekly_cycle(client, auth):
    sub = _create(client, auth, billing_cycle="weekly", start_date="2026-11-01")
    assert sub["renewal_date"] == "2026-11-08"


def test_create_subscription_quarterly_cycle(client, auth):
    sub = _create(client, auth, billing_cycle="quarterly", start_date="2026-11-01")
    assert sub["renewal_date"] == "2027-02-01"


def test_create_subscription_yearly_cycle(client, auth):
    sub = _create(client, auth, billing_cycle="yearly", start_date="2026-11-01")
    assert sub["renewal_date"] == "2027-11-01"


def test_create_subscription_half_yearly_cycle(client, auth):
    sub = _create(client, auth, billing_cycle="half_yearly", start_date="2026-11-01")
    assert sub["renewal_date"] == "2027-05-01"


def test_filter_by_status(client, auth):
    _create(client, auth, service_name=f"Active-{uuid.uuid4().hex[:6]}", status="active")
    paused = _create(client, auth, service_name=f"Paused-{uuid.uuid4().hex[:6]}", status="paused")

    r = client.get("/api/subscriptions", params={"status": "paused"}, headers=auth)
    assert r.status_code == 200
    items = r.json()["items"]
    assert all(item["status"] == "paused" for item in items)


def test_filter_by_category(client, auth):
    # Get a category ID
    r = client.get("/api/categories", headers=auth)
    assert r.status_code == 200
    category_id = r.json()[0]["id"]

    sub = _create(client, auth, category_id=category_id)
    r = client.get("/api/subscriptions", params={"category_id": category_id}, headers=auth)
    assert r.status_code == 200
    items = r.json()["items"]
    assert any(item["id"] == sub["id"] for item in items)


def test_get_subscription_details(client, auth):
    sub = _create(client, auth)
    r = client.get(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 200
    assert r.json()["id"] == sub["id"]
    assert r.json()["service_name"] == sub["service_name"]


def test_cancelled_subscription_status(client, auth):
    sub = _create(client, auth)
    r = client.put(f"/api/subscriptions/{sub['id']}", json={"status": "cancelled"}, headers=auth)
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"


def test_reactivate_subscription(client, auth):
    sub = _create(client, auth, status="paused")
    r = client.put(f"/api/subscriptions/{sub['id']}", json={"status": "active"}, headers=auth)
    assert r.status_code == 200
    assert r.json()["status"] == "active"


def test_custom_renewal_date(client, auth):
    custom_date = "2027-06-15"
    sub = _create(client, auth, renewal_date=custom_date)
    assert sub["renewal_date"] == custom_date
