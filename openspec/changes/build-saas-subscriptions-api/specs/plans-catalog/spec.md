## ADDED Requirements

### Requirement: Create and retrieve plans
The system SHALL allow API clients to create subscription plans with a name, price, currency, billing interval, and activation status, and retrieve a plan by identifier.

#### Scenario: Create a plan successfully
- **WHEN** a client submits a valid create-plan request
- **THEN** the system stores the plan and returns the created plan details

#### Scenario: Reject an invalid plan payload
- **WHEN** a client submits a plan request with a negative price or unsupported billing interval
- **THEN** the system rejects the request with a validation error

#### Scenario: Retrieve an existing plan
- **WHEN** a client requests a plan by an existing identifier
- **THEN** the system returns the stored plan details

### Requirement: List, update, and deactivate plans
The system SHALL allow API clients to list plans, update mutable plan fields, and deactivate a plan so it cannot be used for new subscriptions.

#### Scenario: List plans
- **WHEN** a client requests the plan collection
- **THEN** the system returns the existing plans

#### Scenario: Update a plan successfully
- **WHEN** a client submits a valid update for an existing plan
- **THEN** the system persists the change and returns the updated plan

#### Scenario: Deactivate a plan
- **WHEN** a client deactivates an existing active plan
- **THEN** the system marks the plan as inactive and keeps it available for historical subscription references
