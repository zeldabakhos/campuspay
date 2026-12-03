"""Cycle 3: Tests for PaymentService, monkeypatching, and external isolation.

Lead Test Engineer: Student C
Lead Implementation Engineer: Student A

Workflow (TDD Ping-Pong):
1. Student C writes failing tests (RED) using PyTest's built-in `monkeypatch` fixture.
2. Git commit: `test(cycle3): add mocked notification and integration payment tests`
3. Student A pulls changes and writes code in `src/campuspay/service.py` to make them pass (GREEN).
4. Git commit: `feat(cycle3): implement PaymentService with resilient error handling`
"""

import pytest
import requests
from campuspay.exceptions import (
    InsufficientFundsError,
    MissingApiKeyError,
    NotificationFailedError,
)
from campuspay.service import PaymentService


# A dummy HTTP response class to simulate requests.post responses in unit tests
class DummyResponse:
    def __init__(self, status_code: int = 200, json_data: dict = None):
        self.status_code = status_code
        self._json_data = json_data or {"status": "ok"}

    def json(self):
        return self._json_data


# ==============================================================================
# Task 3.1: Environment Variable Mocking with monkeypatch.setenv (Student C)
# ==============================================================================

def test_notification_missing_api_key_raises(monkeypatch, empty_repo):
    """Verify that MissingApiKeyError is raised when CAMPUSPAY_API_KEY is not set."""
    # TODO [Student C]:
    # 1. Use monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False) to ensure key is missing
    # 2. Instantiate service = PaymentService(empty_repo)
    # 3. with pytest.raises(MissingApiKeyError):
    #        service.send_payment_notification("alice.epita", 1000, "Coffee")
    pass


# ==============================================================================
# Task 3.2: HTTP Network Mocking with monkeypatch.setattr (Student C)
# ==============================================================================

def test_notification_success_mocked(monkeypatch, empty_repo):
    """Verify successful notification delivery when requests.post returns HTTP 200.

    CRITICAL RULE: This test MUST NEVER reach out to the real Internet!
    """
    # TODO [Student C]:
    # 1. Set fake env key: monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_key_123")
    # 2. Define a fake mock function:
    #    def fake_post(url, headers, json, timeout):
    #        assert "Bearer test_secret_key_123" in headers.get("Authorization", "")
    #        assert json["student_id"] == "alice.epita"
    #        return DummyResponse(status_code=200)
    # 3. Use monkeypatch.setattr(requests, "post", fake_post)
    # 4. Instantiate service = PaymentService(empty_repo)
    # 5. result = service.send_payment_notification("alice.epita", 1500, "Cafeteria lunch")
    # 6. Assert result is True
    pass


def test_notification_network_failure_handled(monkeypatch, empty_repo):
    """Verify that network outages (ConnectionError) raise NotificationFailedError cleanly."""
    # TODO [Student C]:
    # 1. monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    # 2. Define fake_post that simulates network timeout or crash:
    #    def fake_failing_post(url, headers, json, timeout):
    #        raise requests.exceptions.ConnectionError("DNS failure: host unreachable")
    # 3. monkeypatch.setattr(requests, "post", fake_failing_post)
    # 4. Instantiate service = PaymentService(empty_repo)
    # 5. with pytest.raises(NotificationFailedError, match="unreachable"):
    #        service.send_payment_notification("alice.epita", 1500, "Cafeteria lunch")
    pass


def test_notification_http_500_raises(monkeypatch, empty_repo):
    """Verify that external HTTP server error responses raise NotificationFailedError."""
    # TODO [Student C]:
    # 1. monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    # 2. monkeypatch.setattr(requests, "post", lambda *a, **k: DummyResponse(status_code=500))
    # 3. with pytest.raises(NotificationFailedError, match="500"):
    #        service.send_payment_notification("alice.epita", 500, "Coffee")
    pass


# ==============================================================================
# Task 3.3: End-to-End Orchestration: pay_with_discount (Student C)
# ==============================================================================

def test_pay_with_discount_success(monkeypatch, funded_repo):
    """Verify that Alice ('boursier') buys a 10.00€ book, receives 20% discount,

    is charged 8.00€ (800 cents), and notification is triggered!
    """
    # TODO [Student C]:
    # 1. monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    # 2. monkeypatch.setattr(requests, "post", lambda *a, **k: DummyResponse(status_code=200))
    # 3. service = PaymentService(funded_repo)
    # 4. charged = service.pay_with_discount("alice.epita", 1000, "Algorithms Book")
    # 5. Assert charged == 800  (1000 - 20% = 800)
    # 6. Assert funded_repo.get_wallet("alice.epita").balance_cents == 4200 (5000 - 800)
    pass


def test_pay_with_discount_insufficient_funds_raises(monkeypatch, funded_repo):
    """Verify that Bob (2000 cents) attempting to buy a 50.00€ item raises InsufficientFundsError."""
    # TODO [Student C]:
    # 1. monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    # 2. service = PaymentService(funded_repo)
    # 3. with pytest.raises(InsufficientFundsError):
    #        service.pay_with_discount("bob.epita", 5000, "Computer monitor")
    # 4. Assert Bob's balance is STILL 2000 cents (no deduction on failure)
    pass
