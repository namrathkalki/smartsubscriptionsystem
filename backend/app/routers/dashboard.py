from datetime import timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.notification import Notification
from app.models.payment import Payment, PaymentStatus
from app.models.subscription import BillingCycle, Subscription, SubscriptionStatus
from app.models.user import User
from app.schemas.payment import PaymentOut
from app.schemas.subscription import SubscriptionOut
from app.utils.dates import today_ist

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

# Approximate number of billing periods per month, used to normalize costs.
PERIODS_PER_MONTH = {
    BillingCycle.WEEKLY: Decimal("4.33"),
    BillingCycle.MONTHLY: Decimal("1"),
    BillingCycle.QUARTERLY: Decimal("1") / Decimal("3"),
    BillingCycle.HALF_YEARLY: Decimal("1") / Decimal("6"),
    BillingCycle.YEARLY: Decimal("1") / Decimal("12"),
}


def monthly_cost(sub: Subscription) -> Decimal:
    return sub.amount * PERIODS_PER_MONTH[sub.billing_cycle]


@router.get("/summary")
def dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    subs = db.scalars(
        select(Subscription)
        .options(joinedload(Subscription.category))
        .where(Subscription.user_id == current_user.id)
        .order_by(Subscription.created_at.desc())
    ).all()

    active = [s for s in subs if s.status == SubscriptionStatus.ACTIVE]
    monthly_total = sum((monthly_cost(s) for s in active), Decimal("0"))

    today = today_ist()
    horizon = today + timedelta(days=30)
    upcoming = [s for s in active if today <= s.renewal_date <= horizon]
    upcoming_amount = sum((monthly_cost(s) for s in upcoming), Decimal("0"))

    unread = db.scalar(
        select(func.count(Notification.id)).where(
            Notification.user_id == current_user.id, Notification.status == "unread"
        )
    ) or 0

    return {
        "total_subscriptions": len(subs),
        "active_subscriptions": len(active),
        "paused_subscriptions": sum(1 for s in subs if s.status == SubscriptionStatus.PAUSED),
        "cancelled_subscriptions": sum(1 for s in subs if s.status == SubscriptionStatus.CANCELLED),
        "monthly_expense": str(monthly_total.quantize(Decimal("0.01"))),
        "yearly_expense": str((monthly_total * 12).quantize(Decimal("0.01"))),
        "upcoming_renewals_30d": len(upcoming),
        "upcoming_amount_30d": str(upcoming_amount.quantize(Decimal("0.01"))),
        "unread_notifications": unread,
        "recent_subscriptions": [SubscriptionOut.model_validate(s) for s in subs[:5]],
        "currency": current_user.currency_preference,
    }


@router.get("/expenses")
def dashboard_expenses(
    months: int = Query(default=12, ge=1, le=36),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Actual paid amounts per month for the last N months."""
    rows = db.execute(
        select(
            func.strftime("%Y-%m", Payment.payment_date).label("month"),
            func.sum(Payment.amount).label("total"),
        )
        .join(Subscription)
        .where(
            Subscription.user_id == current_user.id,
            Payment.status == PaymentStatus.PAID,
        )
        .group_by("month")
        .order_by("month")
    ).all()
    return [{"month": r.month, "total": str(r.total)} for r in rows[-months:]]


@router.get("/upcoming-renewals")
def upcoming_renewals(
    days: int = Query(default=30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = today_ist()
    horizon = today + timedelta(days=days)
    subs = db.scalars(
        select(Subscription)
        .options(joinedload(Subscription.category))
        .where(
            Subscription.user_id == current_user.id,
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.renewal_date >= today,
            Subscription.renewal_date <= horizon,
        )
        .order_by(Subscription.renewal_date.asc())
    ).all()

    items = []
    for s in subs:
        out = SubscriptionOut.model_validate(s)
        data = out.model_dump()
        data["days_until_renewal"] = (s.renewal_date - today).days
        data["monthly_cost"] = str(monthly_cost(s).quantize(Decimal("0.01")))
        items.append(data)
    return {"items": items, "total_amount": str(sum((monthly_cost(s) for s in subs), Decimal("0")).quantize(Decimal("0.01")))}
