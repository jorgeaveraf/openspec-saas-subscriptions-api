"""Application services for business workflows."""

from __future__ import annotations

from datetime import datetime
import hashlib
import hmac
import json

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from subscriptions_api.config import Settings
from subscriptions_api.errors import ConflictError
from subscriptions_api.errors import InvalidStateError
from subscriptions_api.errors import NotFoundError
from subscriptions_api.errors import UnauthorizedError
from subscriptions_api.errors import ValidationAPIError
from subscriptions_api.models import PaymentEvent
from subscriptions_api.models import PaymentOutcome
from subscriptions_api.models import PaymentProcessingStatus
from subscriptions_api.models import Plan
from subscriptions_api.models import Subscription
from subscriptions_api.models import SubscriptionState
from subscriptions_api.models import User
from subscriptions_api.schemas import PaymentWebhookPayload
from subscriptions_api.schemas import PaymentWebhookResult


def utcnow() -> datetime:
    """Return the current UTC timestamp."""

    return datetime.utcnow()


def get_user(session: Session, user_id: str) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise NotFoundError("user not found")
    return user


def get_plan(session: Session, plan_id: str) -> Plan:
    plan = session.get(Plan, plan_id)
    if plan is None:
        raise NotFoundError("plan not found")
    return plan


def get_subscription(session: Session, subscription_id: str) -> Subscription:
    subscription = session.get(Subscription, subscription_id)
    if subscription is None:
        raise NotFoundError("subscription not found")
    return subscription


def save(session: Session, instance):
    """Commit and refresh the instance, translating integrity failures."""

    try:
        session.add(instance)
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise ConflictError("resource conflicts with existing data") from exc
    session.refresh(instance)
    return instance


def commit(session: Session) -> None:
    """Commit the current transaction with integrity error translation."""

    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise ConflictError("resource conflicts with existing data") from exc


def create_subscription(session: Session, user_id: str, plan_id: str, external_payment_reference: str) -> Subscription:
    """Create a pending subscription with plan term snapshots."""

    get_user(session, user_id)
    plan = get_plan(session, plan_id)
    if not plan.is_active:
        raise InvalidStateError("inactive plans cannot accept new subscriptions")

    existing = session.execute(
        select(Subscription).where(Subscription.external_payment_reference == external_payment_reference)
    ).scalar_one_or_none()
    if existing is not None:
        raise ConflictError("externalPaymentReference must be unique")

    subscription = Subscription(
        user_id=user_id,
        plan_id=plan_id,
        external_payment_reference=external_payment_reference,
        state=SubscriptionState.PENDING_ACTIVATION,
        plan_name_snapshot=plan.name,
        price_snapshot=plan.price,
        currency_snapshot=plan.currency,
        interval_snapshot=plan.interval,
    )
    return save(session, subscription)


def cancel_subscription(session: Session, subscription_id: str) -> Subscription:
    """Cancel an active subscription."""

    subscription = get_subscription(session, subscription_id)
    if subscription.state != SubscriptionState.ACTIVE:
        raise InvalidStateError("only active subscriptions can be canceled")
    subscription.state = SubscriptionState.CANCELED
    subscription.canceled_at = utcnow()
    commit(session)
    session.refresh(subscription)
    return subscription


def verify_signature(body: bytes, provided_signature: str, secret: str) -> None:
    """Validate the HMAC SHA256 signature for the webhook body."""

    expected = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    if not provided_signature or not hmac.compare_digest(expected, provided_signature):
        raise UnauthorizedError("invalid payment webhook signature")


def parse_webhook_payload(body: bytes) -> PaymentWebhookPayload:
    """Parse and validate the raw webhook payload."""

    try:
        parsed = json.loads(body.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValidationAPIError("webhook payload must be valid JSON") from exc

    try:
        return PaymentWebhookPayload.model_validate(parsed)
    except ValidationError as exc:
        raise ValidationAPIError(exc.errors()) from exc


def process_payment_webhook(
    session: Session,
    raw_body: bytes,
    payload: PaymentWebhookPayload,
    provided_signature: str,
    settings: Settings,
) -> PaymentWebhookResult:
    """Process a verified payment webhook with idempotent event handling."""

    verify_signature(
        raw_body,
        provided_signature,
        settings.webhook_secret,
    )

    existing_event = session.execute(
        select(PaymentEvent).where(PaymentEvent.provider_event_id == payload.event_id)
    ).scalar_one_or_none()
    if existing_event is not None:
        return PaymentWebhookResult(
            processed=False,
            duplicate=True,
            status="duplicate",
            subscription_id=existing_event.subscription_id,
        )

    event = PaymentEvent(
        provider_event_id=payload.event_id,
        event_type=payload.event_type,
        outcome=payload.outcome,
        external_payment_reference=payload.external_payment_reference,
        signature_valid=True,
    )
    session.add(event)

    if payload.outcome != PaymentOutcome.SUCCESS:
        event.processing_status = PaymentProcessingStatus.IGNORED
        event.failure_reason = "outcome_out_of_scope_for_v1"
        event.processed_at = utcnow()
        commit(session)
        session.refresh(event)
        return PaymentWebhookResult(processed=False, duplicate=False, status="ignored")

    subscription = session.execute(
        select(Subscription).where(
            Subscription.external_payment_reference == payload.external_payment_reference
        )
    ).scalar_one_or_none()
    if subscription is None:
        event.processing_status = PaymentProcessingStatus.FAILED
        event.failure_reason = "unknown_external_payment_reference"
        event.processed_at = utcnow()
        commit(session)
        session.refresh(event)
        return PaymentWebhookResult(processed=False, duplicate=False, status="unknown_reference")

    event.subscription_id = subscription.id

    if subscription.state == SubscriptionState.PENDING_ACTIVATION:
        subscription.state = SubscriptionState.ACTIVE
        subscription.activated_at = utcnow()
        event.processing_status = PaymentProcessingStatus.PROCESSED
        event.processed_at = utcnow()
        commit(session)
        session.refresh(subscription)
        return PaymentWebhookResult(
            processed=True,
            duplicate=False,
            status="activated",
            subscription_id=subscription.id,
        )

    if subscription.state == SubscriptionState.CANCELED:
        event.processing_status = PaymentProcessingStatus.IGNORED
        event.failure_reason = "subscription_canceled"
        event.processed_at = utcnow()
        commit(session)
        return PaymentWebhookResult(
            processed=False,
            duplicate=False,
            status="canceled_subscription",
            subscription_id=subscription.id,
        )

    event.processing_status = PaymentProcessingStatus.IGNORED
    event.failure_reason = "subscription_already_active"
    event.processed_at = utcnow()
    commit(session)
    return PaymentWebhookResult(
        processed=False,
        duplicate=False,
        status="already_active",
        subscription_id=subscription.id,
    )
