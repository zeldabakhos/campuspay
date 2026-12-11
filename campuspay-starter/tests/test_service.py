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


@pytest.fixture(autouse=True)
def block_real_http(monkeypatch):
    """Safety net applied to every test in this file.

    requests.post is replaced by a function that fails the test, so no test can
    ever reach the real network by accident. Tests that expect an HTTP call
    install their own fake with monkeypatch.setattr, which overrides this one.
    monkeypatch restores the real requests.post after each test.
    """

    def refuse_network(*args, **kwargs):
        pytest.fail("Unexpected real HTTP call: requests.post must be mocked in tests")

    monkeypatch.setattr(requests, "post", refuse_network)


# ==============================================================================
# Task 3.1: Environment Variable Mocking with monkeypatch.setenv (Student C)
# ==============================================================================

def test_notification_missing_api_key_raises(monkeypatch, empty_repo):
    """Verify that MissingApiKeyError is raised when CAMPUSPAY_API_KEY is not set."""
    monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False)
    service = PaymentService(empty_repo)

    with pytest.raises(MissingApiKeyError):
        service.send_payment_notification("alice.epita", 1000, "Coffee")


# ==============================================================================
# Task 3.2: HTTP Network Mocking with monkeypatch.setattr (Student C)
# ==============================================================================

def test_notification_success_mocked(monkeypatch, empty_repo):
    """Verify successful notification delivery when requests.post returns HTTP 200.

    CRITICAL RULE: This test MUST NEVER reach out to the real Internet!
    """
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_key_123")
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append({"url": url, "headers": headers, "json": json, "timeout": timeout})
        return DummyResponse(status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(empty_repo)

    result = service.send_payment_notification("alice.epita", 1500, "Cafeteria lunch")

    assert result is True
    assert len(calls) == 1
    call = calls[0]
    assert call["url"] == PaymentService.DEFAULT_NOTIFICATION_URL
    assert call["headers"]["Authorization"] == "Bearer test_secret_key_123"
    assert call["json"] == {
        "student_id": "alice.epita",
        "amount_cents": 1500,
        "message": "Cafeteria lunch",
    }
    assert call["timeout"] == 5.0


def test_notification_network_failure_handled(monkeypatch, empty_repo):
    """Verify that network outages (ConnectionError) raise NotificationFailedError cleanly."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    def fake_failing_post(url, headers=None, json=None, timeout=None):
        raise requests.exceptions.ConnectionError("DNS failure: host unreachable")

    monkeypatch.setattr(requests, "post", fake_failing_post)
    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="Failed to reach notification gateway") as exc_info:
        service.send_payment_notification("alice.epita", 1500, "Cafeteria lunch")

    # The original network error must be chained (`raise ... from err`).
    assert isinstance(exc_info.value.__cause__, requests.exceptions.ConnectionError)


def test_notification_http_500_raises(monkeypatch, empty_repo):
    """Verify that external HTTP server error responses raise NotificationFailedError."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    monkeypatch.setattr(requests, "post", lambda *a, **k: DummyResponse(status_code=500))
    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="500"):
        service.send_payment_notification("alice.epita", 500, "Coffee")


# ==============================================================================
# Task 3.3: End-to-End Orchestration: pay_with_discount (Student C)
# ==============================================================================

def test_pay_with_discount_success(monkeypatch, funded_repo):
    """Verify that Alice ('boursier') buys a 10.00€ book, receives 20% discount,

    is charged 8.00€ (800 cents), and notification is triggered!
    """
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    notifications = []

    def fake_post(url, headers=None, json=None, timeout=None):
        notifications.append(json)
        return DummyResponse(status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(funded_repo)

    charged = service.pay_with_discount("alice.epita", 1000, "Algorithms Book")

    assert charged == 800  # 1000 - 20% = 800
    assert funded_repo.get_wallet("alice.epita").balance_cents == 4200  # 5000 - 800
    assert len(notifications) == 1
    assert notifications[0]["student_id"] == "alice.epita"


def test_pay_with_discount_insufficient_funds_raises(monkeypatch, funded_repo):
    """Verify that Bob (2000 cents) attempting to buy a 50.00€ item raises InsufficientFundsError."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    service = PaymentService(funded_repo)

    # No fake requests.post here on purpose: block_real_http fails the test if a
    # notification is sent for a payment that never went through.
    with pytest.raises(InsufficientFundsError):
        service.pay_with_discount("bob.epita", 5000, "Computer monitor")

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000  # no deduction on failure
