## Context

This change defines the first complete contract for a subscription backend that manages users, plans, subscriptions, and payment-driven activation. The repository does not yet expose an established service shape, so the design should stay portable across implementation frameworks while being concrete about API boundaries, persistence, and lifecycle rules.

The main complexity is not CRUD alone. Subscription creation and payment confirmation must work together without activating a subscription twice, losing payment events, or creating ambiguous billing state. The design therefore centers on a relational data model, explicit subscription state transitions, and idempotent webhook processing.

## Goals / Non-Goals

**Goals:**
- Provide REST-style resources for users, plans, subscriptions, and payment webhooks.
- Define a persistence model that preserves ownership, plan references, and subscription lifecycle timestamps.
- Ensure subscriptions are only activated after a valid successful payment event.
- Make webhook handling idempotent so duplicate provider deliveries do not create inconsistent state.
- Keep requirements testable through clear validation and state transition rules.

**Non-Goals:**
- Implement a full billing ledger, invoices, refunds, or proration.
- Support multiple payment providers in the first version.
- Automate recurring renewals, dunning, or plan-change migrations.
- Add authentication, authorization, or tenant isolation requirements beyond what is needed for the API contract.

## Decisions

### 1. Use four bounded API areas

The API will expose four resource areas:
- `/users` for customer records
- `/plans` for subscription catalog management
- `/subscriptions` for enrollment and lifecycle visibility
- `/webhooks/payments` for provider callbacks

This keeps each responsibility separate and mirrors the capability split in the proposal. The alternative was a single billing endpoint with nested behavior, but that would couple catalog, customer, and payment activation concerns too tightly.

### 2. Use relational persistence with explicit domain entities

The implementation should persist at least these entities:
- `users`
- `plans`
- `subscriptions`
- `payment_events`

`subscriptions` should reference both `user_id` and `plan_id`, and store lifecycle timestamps such as `created_at`, `activated_at`, and `canceled_at`. `payment_events` should store the provider event identifier, event type, signature verification result, subscription reference, and processing status.

The alternative was document-style storage of full subscription payloads, but relational constraints are a better fit because subscriptions depend on stable references and webhook idempotency benefits from unique event identifiers.

### 3. Model subscription activation as a state machine

Subscriptions should begin in `pending_activation` when created through the API. A verified successful payment webhook transitions the subscription to `active` and sets `activated_at`. A cancellation action or terminal cancellation update transitions an active subscription to `canceled` and sets `canceled_at`.

Activation must be one-way for the initial version: a webhook cannot reactivate a canceled subscription, and duplicate successful events for an already active subscription must be treated as idempotent no-ops. The alternative was direct activation on subscription creation, but that would violate the requirement that payment confirmation controls activation.

### 4. Make webhook processing idempotent and transactional

Webhook handlers must verify the provider signature before making any state change. Once verified, processing should occur inside a transaction that:
- records the incoming event if it has not been seen before
- finds the targeted subscription
- applies the activation transition only when the current state allows it
- marks the event as processed

If the event has already been processed, the handler should return success without applying the mutation again. The alternative was best-effort processing without event storage, but that would make retries unsafe.

### 5. Keep plan management mutable but subscription linkage stable

Plans can be created, listed, retrieved, updated, and deactivated. New subscriptions may only be created against active plans. Existing subscriptions remain linked to the plan they were created from even if the plan is later deactivated.

The alternative was hard-deleting or versioning plans in the first version. Hard deletion breaks historical references, and full plan versioning adds complexity before recurring billing behavior exists.

### 6. Enforce validation at API boundaries

The API should reject malformed or inconsistent requests before persistence. This includes:
- required user identity fields
- non-negative plan prices and valid billing intervals
- preventing subscriptions for missing users or plans
- rejecting subscription creation for inactive plans
- rejecting webhook payloads that fail signature verification or omit required identifiers

The alternative was relying on database errors for part of validation, but explicit API validation produces clearer behavior and more stable contracts.

## Risks / Trade-offs

- [Webhook payloads differ by provider] -> Mitigation: define an internal normalized event shape at the webhook boundary and keep provider-specific parsing isolated.
- [Plan updates can change data referenced by active subscriptions] -> Mitigation: treat plan deactivation as blocking new subscriptions only; avoid destructive deletion.
- [Out-of-order or duplicate webhook delivery can produce race conditions] -> Mitigation: use unique provider event IDs and transactional state transitions.
- [The API contract is broader than the current codebase] -> Mitigation: implement in vertical slices with tests for each capability before wiring the full flow together.

## Migration Plan

1. Introduce persistence for users, plans, subscriptions, and payment events.
2. Ship user and plan endpoints first so reference data exists for subscriptions.
3. Add subscription creation and retrieval with `pending_activation` as the initial state.
4. Add webhook verification and activation processing behind a dedicated endpoint.
5. Backfill API documentation and contract tests before exposing the service publicly.

Rollback is straightforward for an unreleased service: disable the webhook endpoint and revert the new routes and schema changes together.

## Open Questions

- Which payment provider will supply the webhook signature scheme and canonical event fields?
- Should subscription creation return a provider-facing payment intent reference in the first implementation, or only create the internal pending record?
- Is soft deletion needed for users, or is immutable historical retention sufficient for the first release?
