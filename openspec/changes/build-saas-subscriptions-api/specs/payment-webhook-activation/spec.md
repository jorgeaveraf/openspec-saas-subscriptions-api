## ADDED Requirements

### Requirement: Verify payment webhook authenticity
The system SHALL verify the payment provider webhook signature before processing the event payload.

#### Scenario: Accept a webhook with a valid signature
- **WHEN** the webhook request contains a valid provider signature and required event fields
- **THEN** the system accepts the event for processing

#### Scenario: Reject a webhook with an invalid signature
- **WHEN** the webhook request contains an invalid or missing provider signature
- **THEN** the system rejects the request and does not mutate subscription state

### Requirement: Activate pending subscriptions after successful payment
The system SHALL activate a `pending_activation` subscription when a verified successful payment event matches the subscription by its stored `externalPaymentReference`.

#### Scenario: Activate a pending subscription
- **WHEN** a verified successful payment event contains an `externalPaymentReference` that matches a subscription in `pending_activation`
- **THEN** the system changes the subscription state to `active` and records the activation timestamp

#### Scenario: Ignore activation for a canceled subscription
- **WHEN** a verified successful payment event contains an `externalPaymentReference` that matches a subscription in `canceled`
- **THEN** the system does not reactivate the subscription

### Requirement: Process webhook events idempotently
The system SHALL process payment webhook events idempotently based on the provider event identifier.

#### Scenario: Ignore a duplicate successful event
- **WHEN** the system receives the same provider event identifier more than once
- **THEN** the system returns a successful response without applying the activation more than once

#### Scenario: Reject a successful event for an unknown subscription
- **WHEN** a verified successful payment event contains an `externalPaymentReference` that does not match any stored subscription
- **THEN** the system records the failed processing result and does not create a subscription implicitly

### Requirement: Exclude non-activation payment states from v1 webhook behavior
The system SHALL limit webhook-driven subscription mutations in v1 to activation of `pending_activation` subscriptions. Failed payment, expired payment, and retry-oriented payment states MUST remain out of scope for v1 webhook handling.

#### Scenario: Ignore unsupported non-activation payment outcomes
- **WHEN** a verified webhook event indicates a failed payment, expired payment, or retry-oriented payment outcome
- **THEN** the system records the event according to its processing rules without introducing new subscription lifecycle states in v1
