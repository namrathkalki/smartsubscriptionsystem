from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.payment import Payment, PaymentStatus
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.user import User
from app.schemas.payment import PaymentCreate, PaymentListOut, PaymentOut
from app.utils.renewals import next_renewal

router = APIRouter(prefix="/api/payments", tags=["payments"])


def _get_owned_payment(db: Session, payment_id: int, user: User) -> Payment:
    payment = db.scalar(
        select(Payment)
        .join(Subscription)
        .options(joinedload(Payment.subscription))
        .where(Payment.id == payment_id, Subscription.user_id == user.id)
    )
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


def _get_owned_subscription(db: Session, sub_id: int, user: User) -> Subscription:
    sub = db.scalar(
        select(Subscription).where(Subscription.id == sub_id, Subscription.user_id == user.id)
    )
    if sub is None:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return sub


@router.get("", response_model=PaymentListOut)
def list_payments(
    subscription_id: int | None = Query(default=None),
    status_filter: PaymentStatus | None = Query(default=None, alias="status"),
    from_date: date | None = Query(default=None),
    to_date: date | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        select(Payment)
        .join(Subscription)
        .options(joinedload(Payment.subscription))
        .where(Subscription.user_id == current_user.id)
    )
    if subscription_id is not None:
        query = query.where(Payment.subscription_id == subscription_id)
    if status_filter is not None:
        query = query.where(Payment.status == status_filter)
    if from_date is not None:
        query = query.where(Payment.payment_date >= from_date)
    if to_date is not None:
        query = query.where(Payment.payment_date <= to_date)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = db.scalars(
        query.order_by(Payment.payment_date.desc(), Payment.id.desc()).offset(skip).limit(limit)
    ).all()
    return PaymentListOut(items=list(items), total=total)


@router.post("", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
def create_payment(
    payload: PaymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sub = _get_owned_subscription(db, payload.subscription_id, current_user)

    # Check for duplicate payment (same subscription, date, amount, and status)
    existing_payment = db.scalar(
        select(Payment).where(
            Payment.subscription_id == payload.subscription_id,
            Payment.payment_date == payload.payment_date,
            Payment.amount == payload.amount,
            Payment.status == payload.status,
        )
    )
    if existing_payment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate payment: a payment with the same details already exists"
        )

    payment = Payment(**payload.model_dump())
    db.add(payment)

    # Only update renewal date for successful payments on active subscriptions
    if payload.status == "paid" and sub.status == SubscriptionStatus.ACTIVE:
        sub.last_payment_date = payload.payment_date

        # Advance renewal date to the next billing period
        # Use the current renewal date as the base to calculate the next one
        sub.renewal_date = next_renewal(sub.start_date, sub.billing_cycle, sub.renewal_date)

    db.commit()
    db.refresh(payment)
    return _get_owned_payment(db, payment.id, current_user)


@router.get("/summary/monthly")
def monthly_summary(
    months: int = Query(default=6, ge=1, le=24),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Total paid amount per month for the last N months."""
    rows = db.execute(
        select(
            func.strftime("%Y-%m", Payment.payment_date).label("month"),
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
    return [{"month": r.month, "total": str(r.total), "count": r.count} for r in rows[-months:]]


@router.get("/{payment_id}", response_model=PaymentOut)
def get_payment(
    payment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _get_owned_payment(db, payment_id, current_user)
