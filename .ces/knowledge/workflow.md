# Workflow

## Checkout review (2026-12-18)

Install the editable dev extra in a separate Python environment. Run uvicorn subscriptions_api.main:app for local development and python3 -m pytest for tests. Exercise a signed webhook against a disposable database for contract changes.

Focused regression entry points include `tests/conftest.py`, `tests/test_plans.py`, `tests/test_subscriptions.py`, `tests/test_users.py`, `tests/test_webhooks.py`.

For CES maintenance, inspect `ces activation . --json`, read the relevant domain, update verified durable facts, run `git diff --check` and confirm scoped Git publication. Machine activation is registered independently for each checkout.

## Source evidence

- [README.md](../../README.md)
- [AGENTS.md](../../AGENTS.md)
- [pyproject.toml](../../pyproject.toml)
- [tests/conftest.py](../../tests/conftest.py)
- [tests/test_plans.py](../../tests/test_plans.py)
- [tests/test_subscriptions.py](../../tests/test_subscriptions.py)
- [tests/test_users.py](../../tests/test_users.py)
- [tests/test_webhooks.py](../../tests/test_webhooks.py)
