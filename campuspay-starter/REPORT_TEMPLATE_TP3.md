# TP 3 — Student Team Report: TDD Relay & CampusPay

**Course:** Engineering Tools — Session 3 (CM3)  
**Institution:** EPITA — School of Engineering and Computer Science  
**Instructor:** Ismail Lachheb

---

## Team Information

| Role | Student name / Git identity | EPITA login | GitHub identity | Assigned lead responsibility |
| :--- | :--- | :--- | :--- | :--- |
| **Student A** | Zelda Bakhos | `zelda.bakhos` | `@zeldabakhos` | Cycle 1 tests (RED) & Cycle 3 service logic (GREEN) |
| **Student B** | Jovany Khater | `jovany.khater` | `@jovanykhater` | Cycle 2 tests (RED) & Cycle 1 wallet logic (GREEN) |
| **Student C** | Michel Joe Zakhia | `michel-joe.zakhia` | `@micheljoezakhia` | Cycle 3 tests (RED) & Cycle 2 repository logic (GREEN) |

- **Team / Group ID:** Group Zelda
- **Team GitHub Repository:** `https://github.com/zeldabakhos/campuspay`

## Part 1: Scaffolding, PyTest Setup & Fixture Architecture

### 1. PyTest Fixture Lifecycle (`yield` vs `return`)

> **Answer:** Before `yield`, `empty_repo` creates a new `WalletRepository`. Pytest provides that repository to the test at the `yield` point. After the test finishes, execution resumes after `yield` and calls `repo.clear()` for teardown. A plain `return` would provide the object but would not provide this post-test cleanup step.

### 2. State Isolation & Flaky Tests

> **Answer:** Tests should not inherit state changed by earlier tests, because that makes results depend on test order and can cause flaky failures. With a session-scoped shared repository, a test could leave wallets or changed balances for later tests. A fresh function-scoped repository and teardown cleanup keep each test independent.

---

## Part 2: TDD Cycle 1 — Models, Validation & Parametrization

**Tests Lead (RED):** Student A  
**Logic Implementer (GREEN):** Student B

### 1. Inventory of Tests Designed for Cycle 1

| Test function | Target | Expected behavior |
| :--- | :--- | :--- |
| `test_wallet_creation_valid` | `Wallet` | Initializes fields and verifies default profile `standard` |
| `test_wallet_creation_negative_balance_raises` | `Wallet` | Raises `NegativeBalanceError` for a negative balance |
| `test_wallet_creation_invalid_profile_raises` | `Wallet` | Raises `InvalidProfileError` for an unknown profile |
| `test_calculate_discount_valid` | `calculate_discount` | Parametrized discounts for profiles, zero amount, and fractional-cent rounding |
| `test_calculate_discount_negative_amount_raises` | `calculate_discount` | Raises `ValueError` for a negative amount |
| `test_calculate_discount_invalid_profile_raises` | `calculate_discount` | Raises `InvalidProfileError` for an unknown profile |

### 2. Parametrized Discount Matrix

```python
@pytest.mark.parametrize(
    "amount_cents, profile, expected_discount",
    [
        (1000, "boursier", 200),
        (1555, "boursier", 311),
        (1003, "boursier", 201),
        (1000, "standard", 0),
        (0, "boursier", 0),
        (0, "standard", 0),
    ],
)
def test_calculate_discount_valid(amount_cents, profile, expected_discount):
    result = calculate_discount(amount_cents, profile)
    assert result == expected_discount
```

### 3. Git TDD Evidence

- **RED:** `07a7858` — `test(cycle1): add tests for wallet validation and parametrized discounts`
- **GREEN:** `f7e3b36` — `feat(cycle1): implement wallet validation and discount logic`
- **Student A follow-up test improvement:** `06b121e` — `test(cycle1): cover default profile and fractional discount rounding`

---

## Part 3: TDD Cycle 2 — In-Memory Store & Atomic Transfers

**Tests Lead (RED):** Student B  
**Logic Implementer (GREEN):** Student C

### 1. Inventory of Tests Designed for Cycle 2

| Test function | Targeted requirement | Expected behavior |
| :--- | :--- | :--- |
| `test_add_and_get_wallet` | Storage and retrieval | Stores and retrieves a wallet by ID |
| `test_add_duplicate_wallet_raises` | Deduplication | Raises `DuplicateAccountError` for an existing ID |
| `test_get_nonexistent_wallet_raises` | Unknown account | Raises `AccountNotFoundError` |
| `test_transfer_success` | Transfer logic | Moves funds accurately between accounts |
| `test_transfer_insufficient_funds_leaves_balances_untouched` | Atomicity | Raises `InsufficientFundsError` and leaves both balances unchanged |
| `test_transfer_negative_amount_raises` | Amount validation | Rejects negative and zero amounts |
| `test_transfer_to_self_raises` | Transfer validation | Rejects transfers to the same account |
| `test_transfer_unknown_account_raises` | Account validation | Rejects unknown sender or receiver |

### 2. Atomic Transfer Verification

```python
def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000

    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob.epita", "alice.epita", 9999)

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
```

### 3. Git TDD Evidence

- **RED:** `d0b00b3` — `test(cycle2): add repo fixtures and atomic transfer tests`
- **GREEN:** `d917a58` — `feat(cycle2): implement wallet repository and atomic transfer`

---

## Part 4: TDD Cycle 3 — External Isolation & Mocking with `monkeypatch`

**Tests Lead (RED):** Student C  
**Logic Implementer (GREEN):** Student A

### 1. Inventory of Tests Designed for Cycle 3

| Test function | Mock target | Scenario |
| :--- | :--- | :--- |
| `test_notification_missing_api_key_raises` | `monkeypatch.delenv` | Missing `CAMPUSPAY_API_KEY` |
| `test_notification_success_mocked` | `monkeypatch.setattr` | Fake HTTP 200 response |
| `test_notification_network_failure_handled` | `monkeypatch.setattr` | Simulated `ConnectionError` |
| `test_notification_http_500_raises` | `monkeypatch.setattr` | Simulated HTTP 500 response |
| `test_pay_with_discount_success` | Fake HTTP post and funded repo | Discounted payment and notification |
| `test_pay_with_discount_insufficient_funds_raises` | Mocked service and funded repo | Insufficient funds do not debit the wallet |
| `test_pay_refunds_wallet_when_notification_fails` | Mocked notification failure | Balance is restored after notification failure |
| `test_pay_charges_expected_amount` | Mocked HTTP post | Standard and boursier purchase cases |
| `test_pay_unknown_account_raises` | Funded repo | Unknown wallet is rejected |

### 2. Network Isolation Proof

> **Answer:** An autouse fixture replaces `requests.post` with a function that fails the test if any test attempts an unexpected HTTP request. Tests that need to exercise the notification path replace that function with a local fake using `monkeypatch.setattr`. Pytest’s `monkeypatch` fixture restores the original function after each test. The full test suite therefore passed without sending real HTTP requests.

### 3. Git TDD Evidence

- **RED:** `75a73b9` — `test(cycle3): add payment and notification tests with mocked HTTP`
- **GREEN:** `fd6dfbc` — `feat(cycle3): implement resilient PaymentService`

---

## Part 5: Quality Gate & Coverage Report

The requested `uv run` command could not build the local package because this environment could not reach PyPI to fetch `setuptools`. The same pytest coverage arguments were run successfully through the project’s existing virtual environment:

```bash
./.venv/bin/pytest --cov=src --cov-branch --cov-report=term-missing
```

```text
============================= test session starts ==============================
platform darwin -- Python 3.13.3, pytest-9.2.0, pluggy-1.7.0
rootdir: campuspay-starter
configfile: pyproject.toml
plugins: cov-7.1.0
collecting ... collected 34 items
============================== 34 passed in 0.09s ==============================

================================ tests coverage ================================
Name                          Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------
src/campuspay/__init__.py         5      0      0      0   100%
src/campuspay/exceptions.py      16      0      0      0   100%
src/campuspay/repository.py      30      0      8      0   100%
src/campuspay/service.py         33      0      6      0   100%
src/campuspay/wallet.py          22      0     10      0   100%
-------------------------------------------------------------------------
TOTAL                           106      0     24      0   100%
Required test coverage of 85.0% reached. Total coverage: 100.00%
```

- **Final branch coverage:** `100%` (24 of 24 branches covered)
