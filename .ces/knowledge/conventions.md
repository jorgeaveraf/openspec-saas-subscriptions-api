# Conventions

## Checkout review (2026-12-18)

Preserve explicit API schemas and limited subscription states. Verify HMAC SHA256 over the raw webhook body and correlate through externalPaymentReference.

Portable CES content is limited to the root routing instructions, `.ces/repository.json` and the six knowledge domains. `.ces/private/` is locally excluded by CES. Global model configuration and machine registry remain in the user CES home.

## Source evidence

- [README.md](../../README.md)
- [AGENTS.md](../../AGENTS.md)
- [pyproject.toml](../../pyproject.toml)
- [tests/conftest.py](../../tests/conftest.py)
- [tests/test_plans.py](../../tests/test_plans.py)
- [tests/test_subscriptions.py](../../tests/test_subscriptions.py)
- [tests/test_users.py](../../tests/test_users.py)
- [tests/test_webhooks.py](../../tests/test_webhooks.py)
