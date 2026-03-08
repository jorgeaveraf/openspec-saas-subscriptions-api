"""Shared test fixtures."""

import json
import hashlib
import hmac
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from subscriptions_api.config import Settings
from subscriptions_api.main import create_app


@pytest.fixture()
def app(tmp_path):
    database_path = tmp_path / "test.db"
    settings = Settings(
        database_url=f"sqlite:///{database_path}",
        webhook_secret="test-secret",
        app_name="Test Subscriptions API",
    )
    return create_app(settings)


@pytest.fixture()
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def webhook_secret():
    return "test-secret"


def sign_payload(payload, secret):
    raw_body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    signature = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return raw_body, signature

