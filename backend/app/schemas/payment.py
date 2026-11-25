from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

PaymentStatus = Literal["paid", "pending", "failed"]


class PaymentCreate(BaseModel):
    subscription_id: int
    amount: Decimal = Field(gt=0)
    payment_date: date
    payment_method: str | None = Field(default=None, max_length=50)
    status: PaymentStatus = "paid"
    transaction_reference: str | None = Field(default=None, max_length=100)


class PaymentUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0)
    payment_date: date | None = None
    payment_method: str | None = None
    status: PaymentStatus | None = None
    transaction_reference: str | None = None


class SubscriptionBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_name: str
    currency: str


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subscription_id: int
    amount: Decimal
    payment_date: date
    payment_method: str | None
    status: str
    transaction_reference: str | None
    created_at: datetime
    subscription: SubscriptionBrief | None = None


class PaymentListOut(BaseModel):
    items: list[PaymentOut]
    total: int
