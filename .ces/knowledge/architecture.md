# Architecture

## Checkout review (2026-12-18)

SaaS Subscriptions API is a FastAPI and SQLAlchemy service for users, plans, subscriptions and payment webhook activation. Source is packaged under src and tests are declared in pyproject.toml.

- pyproject.toml declares saas-subscriptions-api 0.1.0 with Python >=3.9.

The inspected checkout separates `.codex`, `openspec`, `src`, `tests`.

## Source evidence

- [README.md](../../README.md)
- [AGENTS.md](../../AGENTS.md)
- [pyproject.toml](../../pyproject.toml)
- [tests/conftest.py](../../tests/conftest.py)
- [tests/test_plans.py](../../tests/test_plans.py)
- [tests/test_subscriptions.py](../../tests/test_subscriptions.py)
- [tests/test_users.py](../../tests/test_users.py)
- [tests/test_webhooks.py](../../tests/test_webhooks.py)
