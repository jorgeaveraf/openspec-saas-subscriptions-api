# Known errors

## Checkout review (2026-12-18)

A mismatched payment reference cannot activate the intended subscription. Signature validation uses exact request bytes. Failed/expired payment and retry lifecycle expansion needs its own explicit domain design.

Use the cited tests and current source contract to reproduce a reported failure. Record the observed symptom, exact boundary, confirmed cause, correction and target verification when a new incident is established.

## Source evidence

- [README.md](../../README.md)
- [AGENTS.md](../../AGENTS.md)
- [pyproject.toml](../../pyproject.toml)
- [tests/conftest.py](../../tests/conftest.py)
- [tests/test_plans.py](../../tests/test_plans.py)
- [tests/test_subscriptions.py](../../tests/test_subscriptions.py)
- [tests/test_users.py](../../tests/test_users.py)
- [tests/test_webhooks.py](../../tests/test_webhooks.py)
