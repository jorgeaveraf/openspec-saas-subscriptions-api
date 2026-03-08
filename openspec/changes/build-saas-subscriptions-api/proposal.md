## Why

The project needs a clear first version of a SaaS subscriptions API that can manage customers, sell plans, create subscriptions, and activate paid subscriptions from payment provider webhooks. Defining these behaviors now creates the contract for implementation and avoids ambiguous billing flows later.

## What Changes

- Add a users capability for creating, retrieving, listing, and updating subscription customers.
- Add a plans capability for defining the catalog of subscription plans with price, billing interval, and activation status.
- Add a subscriptions capability for creating and tracking plan enrollments, capturing `externalPaymentReference`, and snapshotting plan terms at subscription creation time.
- Add a payment webhook activation capability that validates provider webhook events and activates pending subscriptions by correlating webhook payloads through `externalPaymentReference`.
- Define the v1 subscription lifecycle as exactly `pending_activation`, `active`, and `canceled`.
- Explicitly exclude failed payment, expired payment, and payment retry lifecycle states from v1 scope.
- Define the API behavior, validation rules, and state transitions required for an initial production-ready subscription backend.

## Capabilities

### New Capabilities
- `users-api`: Manage SaaS customer records used as subscription owners.
- `plans-catalog`: Manage subscription plans that users can subscribe to.
- `subscriptions-lifecycle`: Create and track subscriptions between users and plans.
- `payment-webhook-activation`: Process payment webhooks to activate pending subscriptions after successful payment.

### Modified Capabilities
- None.

## Impact

- Introduces new API resources for users, plans, subscriptions, and webhook ingestion.
- Requires persistent storage for users, plans, subscriptions, payment event idempotency, `externalPaymentReference`, and subscription-level plan term snapshots.
- Requires request validation, a constrained three-state subscription lifecycle, webhook signature verification, and webhook correlation by `externalPaymentReference`.
- Defers failed payment, expired payment, and retry-oriented payment state handling to a later change.
- Affects API documentation, data model design, and automated tests for resource workflows and webhook handling.
