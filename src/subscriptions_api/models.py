"""Database models for the subscriptions domain."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional
import uuid

from sqlalchemy import Boolean
from sqlalchemy import DateTime
from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from subscriptions_api.database import Base


def generate_uuid() -> str:
    """Generate a stable string identifier."""

    return str(uuid.uuid4())


def utcnow() -> datetime:
    """Return the current UTC timestamp."""

    return datetime.utcnow()


class BillingInterval(str, Enum):
    MONTH = "month"
    YEAR = "year"


class SubscriptionState(str, Enum):
    PENDING_ACTIVATION = "pending_activation"
    ACTIVE = "active"
    CANCELED = "canceled"


class PaymentOutcome(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    EXPIRED = "expired"
    RETRYING = "retrying"


class PaymentProcessingStatus(str, Enum):
    PROCESSED = "processed"
    IGNORED = "ignored"
    FAILED = "failed"


class User(Base):
    """Subscription owner."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    subscriptions: Mapped[list["Subscription"]] = relationship(back_populates="user")


class Plan(Base):
    """Subscription plan definition."""

    __tablename__ = "plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    interval: Mapped[BillingInterval] = mapped_column(
        SqlEnum(BillingInterval, native_enum=False),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    subscriptions: Mapped[list["Subscription"]] = relationship(back_populates="plan")


class Subscription(Base):
    """Link between a user and a plan."""

    __tablename__ = "subscriptions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    plan_id: Mapped[str] = mapped_column(String(36), ForeignKey("plans.id"), nullable=False)
    external_payment_reference: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    state: Mapped[SubscriptionState] = mapped_column(
        SqlEnum(SubscriptionState, native_enum=False),
        nullable=False,
        default=SubscriptionState.PENDING_ACTIVATION,
    )
    plan_name_snapshot: Mapped[str] = mapped_column(String(255), nullable=False)
    price_snapshot: Mapped[int] = mapped_column(Integer, nullable=False)
    currency_snapshot: Mapped[str] = mapped_column(String(3), nullable=False)
    interval_snapshot: Mapped[BillingInterval] = mapped_column(
        SqlEnum(BillingInterval, native_enum=False),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    activated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    canceled_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    user: Mapped[User] = relationship(back_populates="subscriptions")
    plan: Mapped[Plan] = relationship(back_populates="subscriptions")
    payment_events: Mapped[list["PaymentEvent"]] = relationship(back_populates="subscription")


class PaymentEvent(Base):
    """Incoming payment webhook event for idempotent processing."""

    __tablename__ = "payment_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    provider_event_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(255), nullable=False)
    outcome: Mapped[PaymentOutcome] = mapped_column(
        SqlEnum(PaymentOutcome, native_enum=False),
        nullable=False,
    )
    external_payment_reference: Mapped[str] = mapped_column(String(255), nullable=False)
    signature_valid: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    processing_status: Mapped[PaymentProcessingStatus] = mapped_column(
        SqlEnum(PaymentProcessingStatus, native_enum=False),
        nullable=False,
        default=PaymentProcessingStatus.IGNORED,
    )
    failure_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    subscription_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("subscriptions.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    subscription: Mapped[Optional[Subscription]] = relationship(back_populates="payment_events")
