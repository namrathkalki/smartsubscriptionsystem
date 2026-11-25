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
