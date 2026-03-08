"""HTTP routes for the subscriptions API."""

from typing import List

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Header
from fastapi import Request
from fastapi import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from subscriptions_api.database import get_session
from subscriptions_api.schemas import ErrorResponse
from subscriptions_api.schemas import HealthResponse
from subscriptions_api.schemas import PaymentWebhookResult
from subscriptions_api.schemas import PlanCreate
from subscriptions_api.schemas import PlanRead
from subscriptions_api.schemas import PlanUpdate
from subscriptions_api.schemas import SubscriptionCreate
from subscriptions_api.schemas import SubscriptionRead
from subscriptions_api.schemas import UserCreate
from subscriptions_api.schemas import UserRead
from subscriptions_api.schemas import UserUpdate
from subscriptions_api.services import cancel_subscription
from subscriptions_api.services import create_subscription
from subscriptions_api.services import get_plan
from subscriptions_api.services import get_subscription
from subscriptions_api.services import get_user
from subscriptions_api.services import parse_webhook_payload
from subscriptions_api.services import process_payment_webhook
from subscriptions_api.services import save
from subscriptions_api.models import Plan
from subscriptions_api.models import Subscription
from subscriptions_api.models import User


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post(
    "/users",
    status_code=201,
    response_model=UserRead,
    responses={409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def create_user(payload: UserCreate, session: Session = Depends(get_session)) -> User:
    return save(session, User(name=payload.name, email=payload.email))


@router.get("/users", response_model=List[UserRead])
def list_users(session: Session = Depends(get_session)) -> list[User]:
    return list(session.execute(select(User).order_by(User.created_at)).scalars().all())


@router.get("/users/{user_id}", response_model=UserRead, responses={404: {"model": ErrorResponse}})
def retrieve_user(user_id: str, session: Session = Depends(get_session)) -> User:
    return get_user(session, user_id)


@router.patch(
    "/users/{user_id}",
    response_model=UserRead,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def update_user(user_id: str, payload: UserUpdate, session: Session = Depends(get_session)) -> User:
    user = get_user(session, user_id)
    if payload.name is not None:
        user.name = payload.name
    if payload.email is not None:
        user.email = payload.email
    return save(session, user)


@router.post(
    "/plans",
    status_code=201,
    response_model=PlanRead,
    responses={409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def create_plan(payload: PlanCreate, session: Session = Depends(get_session)) -> Plan:
    return save(
        session,
        Plan(
            name=payload.name,
            price=payload.price,
            currency=payload.currency,
            interval=payload.interval,
            is_active=payload.is_active,
        ),
    )


@router.get("/plans", response_model=List[PlanRead])
def list_plans(session: Session = Depends(get_session)) -> list[Plan]:
    return list(session.execute(select(Plan).order_by(Plan.created_at)).scalars().all())


@router.get("/plans/{plan_id}", response_model=PlanRead, responses={404: {"model": ErrorResponse}})
def retrieve_plan(plan_id: str, session: Session = Depends(get_session)) -> Plan:
    return get_plan(session, plan_id)


@router.patch(
    "/plans/{plan_id}",
    response_model=PlanRead,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def update_plan(plan_id: str, payload: PlanUpdate, session: Session = Depends(get_session)) -> Plan:
    plan = get_plan(session, plan_id)
    if payload.name is not None:
        plan.name = payload.name
    if payload.price is not None:
        plan.price = payload.price
    if payload.currency is not None:
        plan.currency = payload.currency
    if payload.interval is not None:
        plan.interval = payload.interval
    if payload.is_active is not None:
        plan.is_active = payload.is_active
    return save(session, plan)


@router.post(
    "/subscriptions",
    status_code=201,
    response_model=SubscriptionRead,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def create_subscription_endpoint(
    payload: SubscriptionCreate,
    session: Session = Depends(get_session),
) -> Subscription:
    return create_subscription(
        session=session,
        user_id=payload.user_id,
        plan_id=payload.plan_id,
        external_payment_reference=payload.external_payment_reference,
    )


@router.get("/subscriptions", response_model=List[SubscriptionRead])
def list_subscriptions(session: Session = Depends(get_session)) -> list[Subscription]:
    return list(session.execute(select(Subscription).order_by(Subscription.created_at)).scalars().all())


@router.get(
    "/subscriptions/{subscription_id}",
    response_model=SubscriptionRead,
    responses={404: {"model": ErrorResponse}},
)
def retrieve_subscription(subscription_id: str, session: Session = Depends(get_session)) -> Subscription:
    return get_subscription(session, subscription_id)


@router.post(
    "/subscriptions/{subscription_id}/cancel",
    response_model=SubscriptionRead,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def cancel_subscription_endpoint(subscription_id: str, session: Session = Depends(get_session)) -> Subscription:
    return cancel_subscription(session, subscription_id)


@router.post(
    "/webhooks/payments",
    response_model=PaymentWebhookResult,
    responses={401: {"model": ErrorResponse}, 409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
async def payment_webhook(
    request: Request,
    response: Response,
    x_payment_signature: str = Header(default="", alias="X-Payment-Signature"),
    session: Session = Depends(get_session),
) -> PaymentWebhookResult:
    raw_body = await request.body()
    payload = parse_webhook_payload(raw_body)
    result = process_payment_webhook(
        session=session,
        raw_body=raw_body,
        payload=payload,
        provided_signature=x_payment_signature,
        settings=request.app.state.settings,
    )
    if not result.processed:
        response.status_code = 200
    return result
