## ADDED Requirements

### Requirement: Create subscriptions in pending activation state
The system SHALL allow API clients to create a subscription for an existing user and an existing active plan, and the new subscription MUST start in `pending_activation`. Each new subscription MUST persist an `externalPaymentReference` for later webhook correlation and snapshot the selected plan terms as `planNameSnapshot`, `priceSnapshot`, `currencySnapshot`, and `intervalSnapshot` at creation time.

#### Scenario: Create a pending subscription successfully
- **WHEN** a client submits a subscription request with an existing user, an active plan, and a valid `externalPaymentReference`
- **THEN** the system creates the subscription in `pending_activation` state and returns its details with the stored payment reference and plan-term snapshots

#### Scenario: Reject subscriptions for an inactive plan
- **WHEN** a client submits a subscription request for a plan that is inactive
- **THEN** the system rejects the request and does not create the subscription

#### Scenario: Reject subscriptions for missing references
- **WHEN** a client submits a subscription request with a missing user identifier, plan identifier, or `externalPaymentReference`
- **THEN** the system returns a validation or not-found error and does not persist the subscription

### Requirement: Expose subscription lifecycle state
The system SHALL allow API clients to retrieve and list subscriptions with their current state, `externalPaymentReference`, plan-term snapshots, and lifecycle timestamps.

#### Scenario: Retrieve an existing subscription
- **WHEN** a client requests a subscription by an existing identifier
- **THEN** the system returns the subscription state, user reference, plan reference, `externalPaymentReference`, plan-term snapshots, and lifecycle timestamps

#### Scenario: List subscriptions
- **WHEN** a client requests the subscription collection
- **THEN** the system returns the existing subscriptions with their current states, payment references, and plan-term snapshots

### Requirement: Cancel active subscriptions
The system SHALL allow API clients to cancel an active subscription and MUST record the cancellation timestamp.

#### Scenario: Cancel an active subscription
- **WHEN** a client requests cancellation for an active subscription
- **THEN** the system changes the subscription state to `canceled` and stores the cancellation timestamp

#### Scenario: Reject cancellation for a non-active subscription
- **WHEN** a client requests cancellation for a subscription that is not active
- **THEN** the system rejects the request without changing the subscription state

### Requirement: Keep the v1 lifecycle intentionally limited
The system SHALL limit the v1 subscription lifecycle to `pending_activation`, `active`, and `canceled`. Failed payment, expired payment, and retry-oriented payment states MUST remain out of scope for v1.

#### Scenario: Reject unsupported lifecycle state modeling
- **WHEN** an API workflow or persistence operation attempts to assign a subscription a failed payment, expired payment, or retry-oriented state
- **THEN** the system rejects that state as unsupported in v1
