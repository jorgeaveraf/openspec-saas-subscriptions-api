# Decisions

## Checkout review (2026-12-18)

v1 supports pending_activation, active and canceled. Subscription plan terms are captured as snapshots at creation so future plan edits preserve existing subscription terms.

This review uses the checked-out source and its cited contracts. A live deployment or enrolled runtime requires its own target readback. Existing dated entries retain their original status and provenance.

## Source evidence

- [README.md](../../README.md)
- [AGENTS.md](../../AGENTS.md)
- [pyproject.toml](../../pyproject.toml)
- [tests/conftest.py](../../tests/conftest.py)
- [tests/test_plans.py](../../tests/test_plans.py)
- [tests/test_subscriptions.py](../../tests/test_subscriptions.py)
- [tests/test_users.py](../../tests/test_users.py)
- [tests/test_webhooks.py](../../tests/test_webhooks.py)
