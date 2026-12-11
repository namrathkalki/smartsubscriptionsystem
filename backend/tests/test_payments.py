import uuid


def _sub(client, auth, billing_cycle="monthly", start_date="2026-11-01"):
    r = client.post("/api/subscriptions", json={
        "service_name": f"PaySub-{uuid.uuid4().hex[:6]}",
        "amount": 199.0,
        "currency": "INR",
        "billing_cycle": billing_cycle,
        "start_date": start_date,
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


def test_payment_updates_renewal_date_monthly(client, auth):
    """Test that a successful payment updates the renewal date for monthly billing."""
    sub = _sub(client, auth, billing_cycle="monthly", start_date="2026-11-01")
    initial_renewal = sub["renewal_date"]

    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "status": "paid",
    }, headers=auth)
    assert r.status_code == 201

    # Get updated subscription
    r = client.get(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 200
    updated_sub = r.json()

    # Renewal date should have advanced from 2026-12-01 to 2027-01-01
    assert updated_sub["renewal_date"] != initial_renewal
    assert updated_sub["renewal_date"] == "2027-01-01"
    assert updated_sub["last_payment_date"] == "2026-11-01"


def test_payment_updates_renewal_date_weekly(client, auth):
    """Test that a successful payment updates the renewal date for weekly billing."""
    sub = _sub(client, auth, billing_cycle="weekly", start_date="2026-11-01")
    initial_renewal = sub["renewal_date"]

    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "status": "paid",
    }, headers=auth)
    assert r.status_code == 201

    r = client.get(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 200
    updated_sub = r.json()

    # Initial renewal is 2026-11-08, after payment it should advance to 2026-11-15
    assert updated_sub["renewal_date"] != initial_renewal
    assert updated_sub["renewal_date"] == "2026-11-15"


def test_payment_updates_renewal_date_yearly(client, auth):
    """Test that a successful payment updates the renewal date for yearly billing."""
    sub = _sub(client, auth, billing_cycle="yearly", start_date="2026-11-01")
    initial_renewal = sub["renewal_date"]

    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "status": "paid",
    }, headers=auth)
    assert r.status_code == 201

    r = client.get(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 200
    updated_sub = r.json()

    # Initial renewal is 2027-11-01, after payment it should advance to 2028-11-01
    assert updated_sub["renewal_date"] != initial_renewal
    assert updated_sub["renewal_date"] == "2028-11-01"


def test_failed_payment_does_not_update_renewal(client, auth):
    """Test that a failed payment does not update the renewal date."""
    sub = _sub(client, auth, billing_cycle="monthly", start_date="2026-11-01")
    initial_renewal = sub["renewal_date"]

    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "status": "failed",
    }, headers=auth)
    assert r.status_code == 201

    r = client.get(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 200
    updated_sub = r.json()

    # Renewal date should NOT have changed
    assert updated_sub["renewal_date"] == initial_renewal
    assert updated_sub["last_payment_date"] is None


def test_pending_payment_does_not_update_renewal(client, auth):
    """Test that a pending payment does not update the renewal date."""
    sub = _sub(client, auth, billing_cycle="monthly", start_date="2026-11-01")
    initial_renewal = sub["renewal_date"]

    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "status": "pending",
    }, headers=auth)
    assert r.status_code == 201

    r = client.get(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 200
    updated_sub = r.json()

    assert updated_sub["renewal_date"] == initial_renewal
    assert updated_sub["last_payment_date"] is None


def test_duplicate_payment_rejected(client, auth):
    """Test that duplicate payments are rejected."""
    sub = _sub(client, auth)

    payment_data = {
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "status": "paid",
    }

    # First payment should succeed
    r = client.post("/api/payments", json=payment_data, headers=auth)
    assert r.status_code == 201

    # Duplicate payment should fail
    r = client.post("/api/payments", json=payment_data, headers=auth)
    assert r.status_code == 400
    assert "Duplicate payment" in r.json()["detail"]


def test_payment_for_paused_subscription_does_not_update_renewal(client, auth):
    """Test that payment for paused subscription does not update renewal date."""
    sub = _sub(client, auth, billing_cycle="monthly", start_date="2026-11-01")

    # Pause the subscription
    r = client.put(f"/api/subscriptions/{sub['id']}", json={"status": "paused"}, headers=auth)
    assert r.status_code == 200

    initial_renewal = r.json()["renewal_date"]

    # Record payment
    r = client.post("/api/payments", json={
        "subscription_id": sub["id"],
        "amount": 199.0,
        "payment_date": "2026-11-01",
        "status": "paid",
    }, headers=auth)
    assert r.status_code == 201

    r = client.get(f"/api/subscriptions/{sub['id']}", headers=auth)
    assert r.status_code == 200
    updated_sub = r.json()

    # Renewal date should NOT have changed for paused subscription
    assert updated_sub["renewal_date"] == initial_renewal
