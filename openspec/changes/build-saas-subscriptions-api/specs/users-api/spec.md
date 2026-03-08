## ADDED Requirements

### Requirement: Create and retrieve users
The system SHALL allow API clients to create a user record with the required customer identity fields and retrieve that user by identifier.

#### Scenario: Create a user successfully
- **WHEN** a client submits a valid create-user request with all required fields
- **THEN** the system creates the user record and returns the persisted user details with a unique identifier

#### Scenario: Reject an invalid user payload
- **WHEN** a client submits a create-user request missing a required field
- **THEN** the system rejects the request with a validation error and does not persist a user

#### Scenario: Retrieve an existing user
- **WHEN** a client requests a user by an existing identifier
- **THEN** the system returns the stored user details for that identifier

### Requirement: List and update users
The system SHALL allow API clients to list existing users and update mutable user fields without changing the user identifier.

#### Scenario: List users
- **WHEN** a client requests the user collection
- **THEN** the system returns the existing user records

#### Scenario: Update a user successfully
- **WHEN** a client submits a valid update for an existing user
- **THEN** the system persists the mutable field changes and returns the updated user record

#### Scenario: Reject updates for a missing user
- **WHEN** a client submits an update for a user identifier that does not exist
- **THEN** the system returns a not-found response and does not create a new user implicitly
