## 1. Persistence and domain foundation

- [x] 1.1 Create the domain models and persistence schema for users, plans, subscriptions, and payment events, including `externalPaymentReference` and subscription plan-term snapshot fields
- [x] 1.2 Add lifecycle and integrity constraints for the `pending_activation`/`active`/`canceled` subscription states, foreign keys, timestamps, unique payment provider event IDs, and webhook correlation by `externalPaymentReference`
- [x] 1.3 Implement shared request validation and error response handling for resource lookups, malformed payloads, and invalid state transitions

## 2. Users and plans API

- [x] 2.1 Implement user create, retrieve, list, and update endpoints with validation for required customer identity fields
- [x] 2.2 Implement plan create, retrieve, list, and update endpoints with validation for price, currency, billing interval, and activation status
- [x] 2.3 Implement plan deactivation behavior that blocks new subscriptions while preserving existing plan references

## 3. Subscription lifecycle API

- [x] 3.1 Implement subscription creation for existing users and active plans with `pending_activation` as the initial state, storing `externalPaymentReference` and plan-term snapshots at creation time
- [x] 3.2 Implement subscription retrieve and list endpoints that expose state, user reference, plan reference, `externalPaymentReference`, plan-term snapshots, and lifecycle timestamps
- [x] 3.3 Implement active subscription cancellation with timestamp recording and rejection of invalid cancellation states

## 4. Payment webhook activation

- [x] 4.1 Implement the payment webhook endpoint and signature verification boundary for provider callbacks
- [x] 4.2 Implement transactional webhook processing that records payment events and activates eligible pending subscriptions by matching webhook data to `externalPaymentReference`
- [x] 4.3 Implement idempotent duplicate-event handling and failure recording for unknown `externalPaymentReference` values or invalid activation targets while leaving failed, expired, and retry payment states out of v1

## 5. Verification and documentation

- [x] 5.1 Add automated tests covering user, plan, subscription, and webhook success and validation scenarios from the specs, including snapshot persistence and `externalPaymentReference` correlation
- [x] 5.2 Add tests for duplicate webhook delivery, canceled subscription activation attempts, inactive-plan subscription rejection, and the absence of failed, expired, and retry payment states in v1 behavior
- [x] 5.3 Document the API resources, three-state subscription model, snapshot fields, and webhook contract required to operate the service
