"""Pydantic schemas for request and response models."""

from datetime import datetime
from typing import Any
from typing import Optional

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import EmailStr
from pydantic import Field
from pydantic import field_validator

from subscriptions_api.models import BillingInterval
from subscriptions_api.models import PaymentOutcome
from subscriptions_api.models import SubscriptionState


def to_camel(value: str) -> str:
    """Convert snake_case to camelCase."""

    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class APISchema(BaseModel):
    """Base schema with camelCase serialization."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
        use_enum_values=True,
    )


class HealthResponse(APISchema):
    status: str


class UserCreate(APISchema):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value


class UserUpdate(APISchema):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None

    @field_validator("name")
    @classmethod
    def strip_optional_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value


class UserRead(APISchema):
    id: str
    name: str
    email: EmailStr
    created_at: datetime
    updated_at: datetime


class PlanCreate(APISchema):
    name: str = Field(min_length=1, max_length=255)
    price: int = Field(ge=0)
    currency: str = Field(min_length=3, max_length=3)
    interval: BillingInterval
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def strip_plan_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.upper()


class PlanUpdate(APISchema):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    price: Optional[int] = Field(default=None, ge=0)
    currency: Optional[str] = Field(default=None, min_length=3, max_length=3)
    interval: Optional[BillingInterval] = None
    is_active: Optional[bool] = None

    @field_validator("name")
    @classmethod
    def strip_optional_plan_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value

    @field_validator("currency")
    @classmethod
    def normalize_optional_currency(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return value.upper()


class PlanRead(APISchema):
    id: str
    name: str
    price: int
    currency: str
    interval: BillingInterval
    is_active: bool
    created_at: datetime
    updated_at: datetime


class SubscriptionCreate(APISchema):
    user_id: str
    plan_id: str
    external_payment_reference: str = Field(min_length=1, max_length=255)

    @field_validator("external_payment_reference")
    @classmethod
    def strip_reference(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("externalPaymentReference must not be blank")
        return value


class SubscriptionRead(APISchema):
    id: str
    user_id: str
    plan_id: str
    state: SubscriptionState
    external_payment_reference: str
    plan_name_snapshot: str
    price_snapshot: int
    currency_snapshot: str
    interval_snapshot: BillingInterval
    created_at: datetime
    activated_at: Optional[datetime]
    canceled_at: Optional[datetime]


class PaymentWebhookPayload(APISchema):
    event_id: str = Field(min_length=1, max_length=255)
    event_type: str = Field(min_length=1, max_length=255)
    outcome: PaymentOutcome
    external_payment_reference: str = Field(min_length=1, max_length=255)


class PaymentWebhookResult(APISchema):
    processed: bool
    duplicate: bool
    status: str
    subscription_id: Optional[str] = None


class ErrorResponse(APISchema):
    error: str
    detail: Any

