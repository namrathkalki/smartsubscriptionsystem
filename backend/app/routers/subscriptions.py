from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.subscription import BillingCycle, Subscription, SubscriptionStatus
from app.models.user import User
from app.schemas.subscription import SubscriptionCreate, SubscriptionListOut, SubscriptionOut, SubscriptionUpdate
from app.utils.renewals import next_renewal

router = APIRouter(prefix="/api/subscriptions", tags=["subscriptions"])


def _get_owned(db: Session, sub_id: int, user: User) -> Subscription:
    sub = db.scalar(
        select(Subscription)
        .options(joinedload(Subscription.category))
        .where(Subscription.id == sub_id, Subscription.user_id == user.id)
    )
    if sub is None:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return sub


@router.get("", response_model=SubscriptionListOut)
def list_subscriptions(
    search: str | None = Query(default=None),
    category_id: int | None = Query(default=None),
    status_filter: SubscriptionStatus | None = Query(default=None, alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        select(Subscription)
        .options(joinedload(Subscription.category))
        .where(Subscription.user_id == current_user.id)
    )
    if search:
        query = query.where(Subscription.service_name.ilike(f"%{search}%"))
    if category_id is not None:
        query = query.where(Subscription.category_id == category_id)
    if status_filter is not None:
        query = query.where(Subscription.status == status_filter)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = db.scalars(query.order_by(Subscription.renewal_date.asc()).offset(skip).limit(limit)).all()
    return SubscriptionListOut(items=list(items), total=total)


@router.post("", response_model=SubscriptionOut, status_code=status.HTTP_201_CREATED)
def create_subscription(
    payload: SubscriptionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = payload.model_dump()
    cycle = BillingCycle(data["billing_cycle"])
    if data.get("renewal_date") is None:
        data["renewal_date"] = next_renewal(data["start_date"], cycle, data["start_date"])

    sub = Subscription(user_id=current_user.id, **data)
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return _get_owned(db, sub.id, current_user)


@router.get("/{sub_id}", response_model=SubscriptionOut)
def get_subscription(
    sub_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _get_owned(db, sub_id, current_user)


@router.put("/{sub_id}", response_model=SubscriptionOut)
def update_subscription(
    sub_id: int,
    payload: SubscriptionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sub = _get_owned(db, sub_id, current_user)
    data = payload.model_dump(exclude_unset=True)

    cycle_changed = "billing_cycle" in data and BillingCycle(data["billing_cycle"]) != sub.billing_cycle
    start_changed = "start_date" in data and data["start_date"] != sub.start_date
    if "renewal_date" not in data and (cycle_changed or start_changed):
        new_cycle = BillingCycle(data.get("billing_cycle", sub.billing_cycle.value))
        new_start = data.get("start_date", sub.start_date)
        data["renewal_date"] = next_renewal(new_start, new_cycle, new_start)

    for field, value in data.items():
        setattr(sub, field, value)

    db.commit()
    db.refresh(sub)
    return _get_owned(db, sub.id, current_user)


@router.delete("/{sub_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(
    sub_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sub = _get_owned(db, sub_id, current_user)
    db.delete(sub)
    db.commit()
