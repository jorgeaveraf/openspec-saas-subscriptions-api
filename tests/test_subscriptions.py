"""Subscription lifecycle tests."""


def create_user_and_plan(client, active=True):
    user_response = client.post(
        "/users",
        json={"name": "Grace Hopper", "email": "grace@example.com"},
    )
    plan_response = client.post(
        "/plans",
        json={
            "name": "Pro",
            "price": 9900,
            "currency": "USD",
            "interval": "month",
            "isActive": active,
        },
    )
    return user_response.json(), plan_response.json()


def test_create_and_retrieve_subscription_snapshots(client):
    user, plan = create_user_and_plan(client)

    response = client.post(
        "/subscriptions",
        json={
            "userId": user["id"],
            "planId": plan["id"],
            "externalPaymentReference": "payref-123",
        },
    )

    assert response.status_code == 201
    created = response.json()
    assert created["state"] == "pending_activation"
    assert created["externalPaymentReference"] == "payref-123"
    assert created["planNameSnapshot"] == "Pro"
    assert created["priceSnapshot"] == 9900
    assert created["currencySnapshot"] == "USD"
    assert created["intervalSnapshot"] == "month"

    get_response = client.get(f"/subscriptions/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == created["id"]

    list_response = client.get("/subscriptions")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


def test_subscription_rejects_missing_or_inactive_references(client):
    user, inactive_plan = create_user_and_plan(client, active=False)

    missing_reference_response = client.post(
        "/subscriptions",
        json={"userId": user["id"], "planId": inactive_plan["id"]},
    )
    assert missing_reference_response.status_code == 422
    assert missing_reference_response.json()["error"] == "validation_error"

    inactive_plan_response = client.post(
        "/subscriptions",
        json={
            "userId": user["id"],
            "planId": inactive_plan["id"],
            "externalPaymentReference": "payref-inactive",
        },
    )
    assert inactive_plan_response.status_code == 409
    assert inactive_plan_response.json()["error"] == "invalid_state"


def test_cancel_only_allows_active_subscriptions(client, webhook_secret):
    user, plan = create_user_and_plan(client)

    create_response = client.post(
        "/subscriptions",
        json={
            "userId": user["id"],
            "planId": plan["id"],
            "externalPaymentReference": "cancel-ref",
        },
    )
    subscription = create_response.json()

    pending_cancel = client.post(f"/subscriptions/{subscription['id']}/cancel")
    assert pending_cancel.status_code == 409
    assert pending_cancel.json()["error"] == "invalid_state"

    from conftest import sign_payload

    payload = {
        "eventId": "evt-activate-cancel",
        "eventType": "payment.succeeded",
        "outcome": "success",
        "externalPaymentReference": "cancel-ref",
    }
    raw_body, signature = sign_payload(payload, webhook_secret)
    activate_response = client.post(
        "/webhooks/payments",
        content=raw_body,
        headers={"X-Payment-Signature": signature, "Content-Type": "application/json"},
    )
    assert activate_response.status_code == 200

    cancel_response = client.post(f"/subscriptions/{subscription['id']}/cancel")
    assert cancel_response.status_code == 200
    canceled = cancel_response.json()
    assert canceled["state"] == "canceled"
    assert canceled["canceledAt"] is not None

