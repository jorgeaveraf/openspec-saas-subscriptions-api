# SaaS Subscriptions API

Small FastAPI service for managing users, plans, subscriptions, and payment webhook activation.

## Requirements

- Python 3.9+

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .[dev]
```

## Run

```bash
uvicorn subscriptions_api.main:app --reload
```

## Test

```bash
python3 -m pytest
```

## Resources

- `POST /users`
- `GET /users`
- `GET /users/{userId}`
- `PATCH /users/{userId}`
- `POST /plans`
- `GET /plans`
- `GET /plans/{planId}`
- `PATCH /plans/{planId}`
- `POST /subscriptions`
- `GET /subscriptions`
- `GET /subscriptions/{subscriptionId}`
- `POST /subscriptions/{subscriptionId}/cancel`
- `POST /webhooks/payments`

## Subscription lifecycle

The v1 lifecycle is intentionally limited to:

- `pending_activation`
- `active`
- `canceled`

Failed payment, expired payment, and retry-oriented payment states are deliberately out of scope for v1.

## Plan snapshots

Subscriptions capture plan terms when created and persist:

- `planNameSnapshot`
- `priceSnapshot`
- `currencySnapshot`
- `intervalSnapshot`

These snapshots keep existing subscriptions stable even when plans are updated or deactivated later.

## Payment webhook contract

Webhook activation is correlated through `externalPaymentReference`, which is stored on the subscription at creation time. The payment provider must send that same reference in the webhook payload.

The webhook endpoint expects:

- Header: `X-Payment-Signature`
- Body fields:
  - `eventId`
  - `eventType`
  - `outcome`
  - `externalPaymentReference`

The signature is an HMAC SHA256 hex digest of the raw JSON body using the shared webhook secret from `WEBHOOK_SECRET`.
