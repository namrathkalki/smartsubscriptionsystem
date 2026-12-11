from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

BillingCycle = Literal["weekly", "monthly", "quarterly", "half_yearly", "yearly"]
SubscriptionStatus = Literal["active", "paused", "cancelled"]


class SubscriptionBase(BaseModel):
    service_name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    amount: Decimal = Field(gt=0, le=Decimal("9999999999.99"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    billing_cycle: BillingCycle
    start_date: date
    payment_method: str | None = Field(default=None, max_length=50)
    status: SubscriptionStatus = "active"
    notes: str | None = None
    category_id: int | None = None


class SubscriptionCreate(SubscriptionBase):
    renewal_date: date | None = None


class SubscriptionUpdate(BaseModel):
    service_name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    amount: Decimal | None = Field(default=None, gt=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    billing_cycle: BillingCycle | None = None
    start_date: date | None = None
    renewal_date: date | None = None
    payment_method: str | None = Field(default=None, max_length=50)
    status: SubscriptionStatus | None = None
    notes: str | None = None
    category_id: int | None = None


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None


class SubscriptionOut(SubscriptionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    renewal_date: date
    last_payment_date: date | None = None
    created_at: datetime
    updated_at: datetime
    category: CategoryOut | None = None


class SubscriptionListOut(BaseModel):
    items: list[SubscriptionOut]
    total: int
