import csv
import io
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.payment import Payment, PaymentStatus
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.user import User
from app.routers.dashboard import monthly_cost

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/monthly")
def monthly_analytics(
    months: int = Query(default=12, ge=1, le=36),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Actual payments per month + projected recurring cost for the current month."""
    rows = db.execute(
        select(
            func.to_char(Payment.payment_date, "YYYY-MM").label("month"),
            func.sum(Payment.amount).label("total"),
            func.count(Payment.id).label("count"),
        )
        .join(Subscription)
        .where(
            Subscription.user_id == current_user.id,
            Payment.status == PaymentStatus.PAID,
        )
        .group_by("month")
        .order_by("month")
    ).all()

    active = db.scalars(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )
    ).all()
    projected = sum((monthly_cost(s) for s in active), Decimal("0"))

    return {
        "payments": [
            {"month": r.month, "total": str(r.total), "count": r.count} for r in rows[-months:]
        ],
        "projected_monthly_cost": str(projected.quantize(Decimal("0.01"))),
    }


@router.get("/yearly")
def yearly_analytics(
    years: int = Query(default=5, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(
            func.to_char(Payment.payment_date, "YYYY").label("year"),
            func.sum(Payment.amount).label("total"),
            func.count(Payment.id).label("count"),
        )
        .join(Subscription)
        .where(
            Subscription.user_id == current_user.id,
            Payment.status == PaymentStatus.PAID,
        )
        .group_by("year")
        .order_by("year")
    ).all()
    return [
        {"year": r.year, "total": str(r.total), "count": r.count} for r in rows[-years:]
    ]


@router.get("/categories")
def category_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Normalized monthly cost grouped by category for active subscriptions."""
    subs = db.scalars(
        select(Subscription)
        .options(joinedload(Subscription.category))
        .where(
            Subscription.user_id == current_user.id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )
    ).all()

    totals: dict[str, Decimal] = {}
    for s in subs:
        name = s.category.name if s.category else "Uncategorized"
        totals[name] = totals.get(name, Decimal("0")) + monthly_cost(s)

    return [
        {"category": name, "monthly_cost": str(total.quantize(Decimal("0.01")))}
        for name, total in sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    ]


@router.get("/subscriptions")
def subscription_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Most expensive subscriptions by normalized monthly cost."""
    subs = db.scalars(
        select(Subscription)
        .options(joinedload(Subscription.category))
        .where(
            Subscription.user_id == current_user.id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )
    ).all()
    items = sorted(
        (
            {
                "id": s.id,
                "service_name": s.service_name,
                "category": s.category.name if s.category else None,
                "amount": str(s.amount),
                "currency": s.currency,
                "billing_cycle": s.billing_cycle.value,
                "monthly_cost": str(monthly_cost(s).quantize(Decimal("0.01"))),
                "renewal_date": s.renewal_date.isoformat(),
            }
            for s in subs
        ),
        key=lambda x: Decimal(x["monthly_cost"]),
        reverse=True,
    )
    return items


@router.get("/export")
def export_payments_csv(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    payments = db.scalars(
        select(Payment)
        .join(Subscription)
        .options(joinedload(Payment.subscription))
        .where(Subscription.user_id == current_user.id)
        .order_by(Payment.payment_date.desc())
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Subscription", "Amount", "Currency", "Method", "Status", "Reference"])
    for p in payments:
        sub = p.subscription
        writer.writerow([
            p.payment_date.isoformat(),
            sub.service_name if sub else "",
            str(p.amount),
            sub.currency if sub else "",
            p.payment_method or "",
            p.status.value if hasattr(p.status, "value") else p.status,
            p.transaction_reference or "",
        ])
    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=subscription_payments.csv"},
    )
