from app.utils.renewals import next_renewal
from app.models.subscription import BillingCycle


def test_monthly_renewal():
    from datetime import date
    assert next_renewal(date(2026, 11, 1), BillingCycle.MONTHLY, date(2026, 11, 1)) == date(2026, 12, 1)


def test_yearly_renewal():
    from datetime import date
    assert next_renewal(date(2026, 1, 15), BillingCycle.YEARLY, date(2026, 6, 1)) == date(2027, 1, 15)


def test_weekly_renewal():
    from datetime import date
    assert next_renewal(date(2026, 11, 1), BillingCycle.WEEKLY, date(2026, 11, 1)) == date(2026, 11, 8)


def test_quarterly_renewal():
    from datetime import date
    assert next_renewal(date(2026, 11, 30), BillingCycle.QUARTERLY, date(2026, 11, 30)) == date(2027, 2, 28)


def test_dashboard_summary(client, auth):
    r = client.get("/api/dashboard/summary", headers=auth)
    assert r.status_code == 200
    d = r.json()
    for key in ["total_subscriptions", "active_subscriptions", "monthly_expense", "yearly_expense", "upcoming_renewals_30d"]:
        assert key in d


def test_dashboard_expenses(client, auth):
    r = client.get("/api/dashboard/expenses", headers=auth)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_analytics_endpoints(client, auth):
    assert client.get("/api/analytics/monthly", headers=auth).status_code == 200
    assert client.get("/api/analytics/yearly", headers=auth).status_code == 200
    assert client.get("/api/analytics/categories", headers=auth).status_code == 200
    assert client.get("/api/analytics/subscriptions", headers=auth).status_code == 200


def test_analytics_export_csv(client, auth):
    r = client.get("/api/analytics/export", headers=auth)
    assert r.status_code == 200
    assert "text/csv" in r.headers["content-type"]
    assert "Date,Subscription" in r.text


def test_notifications_endpoints(client, auth):
    r = client.get("/api/notifications", headers=auth)
    assert r.status_code == 200
    r2 = client.get("/api/notifications/unread-count", headers=auth)
    assert r2.status_code == 200 and "unread" in r2.json()


def test_dashboard_upcoming_renewals(client, auth):
    r = client.get("/api/dashboard/upcoming-renewals", headers=auth)
    assert r.status_code == 200
    d = r.json()
    assert "items" in d
    assert "total_amount" in d
    assert isinstance(d["items"], list)


def test_analytics_empty_data(client, auth):
    """Test analytics with no payments returns empty arrays"""
    r = client.get("/api/analytics/monthly", headers=auth)
    assert r.status_code == 200
    assert isinstance(r.json()["payments"], list)


def test_analytics_months_parameter(client, auth):
    """Test analytics months parameter"""
    r = client.get("/api/analytics/monthly?months=3", headers=auth)
    assert r.status_code == 200
    assert len(r.json()["payments"]) <= 3


def test_dashboard_requires_auth(client):
    """Test dashboard endpoints require authentication"""
    assert client.get("/api/dashboard/summary").status_code == 401
    assert client.get("/api/dashboard/expenses").status_code == 401


def test_analytics_requires_auth(client):
    """Test analytics endpoints require authentication"""
    assert client.get("/api/analytics/monthly").status_code == 401
    assert client.get("/api/analytics/export").status_code == 401


def test_notifications_mark_as_read(client, auth):
    """Test marking notification as read"""
    r = client.get("/api/notifications", headers=auth)
    assert r.status_code == 200
    notifications = r.json()
    if notifications:
        notification_id = notifications[0]["id"]
        r = client.patch(f"/api/notifications/{notification_id}/read", headers=auth)
        assert r.status_code == 200


def test_notifications_other_user_isolation(client, auth, other_auth):
    """Test notifications are isolated between users"""
    r = client.get("/api/notifications", headers=auth)
    assert r.status_code == 200
    user_notifications = r.json()

    r2 = client.get("/api/notifications", headers=other_auth)
    assert r2.status_code == 200
    other_notifications = r2.json()

    # They should be different lists
    assert user_notifications != other_notifications or len(user_notifications) == 0
