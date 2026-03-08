"""Payment webhook tests."""

from conftest import sign_payload


def create_subscription(client, email, plan_name, reference):
    user_response = client.post("/users", json={"name": "User", "email": email})
    plan_response = client.post(
        "/plans",
        json={
            "name": plan_name,
            "price": 4900,
            "currency": "USD",
            "interval": "month",
            "isActive": True,
        },
    )
    subscription_response = client.post(
        "/subscriptions",
        json={
            "userId": user_response.json()["id"],
            "planId": plan_response.json()["id"],
            "externalPaymentReference": reference,
        },
    )
    return subscription_response.json()


def test_webhook_rejects_invalid_signature(client):
    payload = {
        "eventId": "evt-bad-signature",
        "eventType": "payment.succeeded",
        "outcome": "success",
        "externalPaymentReference": "missing-subscription",
    }
    raw_body, _ = sign_payload(payload, "different-secret")

    response = client.post(
        "/webhooks/payments",
        content=raw_body,
        headers={"X-Payment-Signature": "bad-signature", "Content-Type": "application/json"},
    )
    assert response.status_code == 401
    assert response.json()["error"] == "unauthorized"


def test_webhook_activates_subscription_and_is_idempotent(client, webhook_secret):
    subscription = create_subscription(client, "activation@example.com", "Growth", "growth-ref")
    payload = {
        "eventId": "evt-success",
        "eventType": "payment.succeeded",
        "outcome": "success",
        "externalPaymentReference": "growth-ref",
    }
    raw_body, signature = sign_payload(payload, webhook_secret)

    first_response = client.post(
        "/webhooks/payments",
        content=raw_body,
        headers={"X-Payment-Signature": signature, "Content-Type": "application/json"},
    )
    assert first_response.status_code == 200
    assert first_response.json()["processed"] is True
    assert first_response.json()["status"] == "activated"

    refreshed = client.get(f"/subscriptions/{subscription['id']}")
    assert refreshed.json()["state"] == "active"
    assert refreshed.json()["activatedAt"] is not None

    duplicate_response = client.post(
        "/webhooks/payments",
        content=raw_body,
        headers={"X-Payment-Signature": signature, "Content-Type": "application/json"},
    )
    assert duplicate_response.status_code == 200
    assert duplicate_response.json()["duplicate"] is True
    assert duplicate_response.json()["status"] == "duplicate"


def test_webhook_handles_unknown_reference_and_out_of_scope_outcomes(client, webhook_secret):
    unknown_payload = {
        "eventId": "evt-unknown-reference",
        "eventType": "payment.succeeded",
        "outcome": "success",
        "externalPaymentReference": "does-not-exist",
    }
    raw_body, signature = sign_payload(unknown_payload, webhook_secret)

    unknown_response = client.post(
        "/webhooks/payments",
        content=raw_body,
        headers={"X-Payment-Signature": signature, "Content-Type": "application/json"},
    )
    assert unknown_response.status_code == 200
    assert unknown_response.json()["status"] == "unknown_reference"

    subscription = create_subscription(client, "retry@example.com", "Scale", "retry-ref")
    failed_payload = {
        "eventId": "evt-failed-outcome",
        "eventType": "payment.failed",
        "outcome": "failed",
        "externalPaymentReference": "retry-ref",
    }
    failed_body, failed_signature = sign_payload(failed_payload, webhook_secret)
    failed_response = client.post(
        "/webhooks/payments",
        content=failed_body,
        headers={"X-Payment-Signature": failed_signature, "Content-Type": "application/json"},
    )
    assert failed_response.status_code == 200
    assert failed_response.json()["status"] == "ignored"

    refreshed = client.get(f"/subscriptions/{subscription['id']}")
    assert refreshed.status_code == 200
    assert refreshed.json()["state"] == "pending_activation"


def test_webhook_does_not_reactivate_canceled_subscription(client, webhook_secret):
    subscription = create_subscription(client, "cancelled@example.com", "Enterprise", "cancelled-ref")
    activate_payload = {
        "eventId": "evt-activate-before-cancel",
        "eventType": "payment.succeeded",
        "outcome": "success",
        "externalPaymentReference": "cancelled-ref",
    }
    activate_body, activate_signature = sign_payload(activate_payload, webhook_secret)
    client.post(
        "/webhooks/payments",
        content=activate_body,
        headers={"X-Payment-Signature": activate_signature, "Content-Type": "application/json"},
    )

    cancel_response = client.post(f"/subscriptions/{subscription['id']}/cancel")
    assert cancel_response.status_code == 200

    second_payload = {
        "eventId": "evt-success-after-cancel",
        "eventType": "payment.succeeded",
        "outcome": "success",
        "externalPaymentReference": "cancelled-ref",
    }
    second_body, second_signature = sign_payload(second_payload, webhook_secret)
    second_response = client.post(
        "/webhooks/payments",
        content=second_body,
        headers={"X-Payment-Signature": second_signature, "Content-Type": "application/json"},
    )
    assert second_response.status_code == 200
    assert second_response.json()["status"] == "canceled_subscription"

    refreshed = client.get(f"/subscriptions/{subscription['id']}")
    assert refreshed.json()["state"] == "canceled"
