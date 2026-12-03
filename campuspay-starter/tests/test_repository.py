"""Cycle 2: Tests for WalletRepository and atomic transaction guarantees.

Lead Test Engineer: Student B
Lead Implementation Engineer: Student C

Workflow (TDD Ping-Pong):
1. Student B writes failing tests (RED) in this file using the fixtures in conftest.py.
2. Git commit: `test(cycle2): add tests for repo storage and atomic transfers`
3. Student C pulls changes and writes minimal code in `src/campuspay/repository.py` to make them pass (GREEN).
4. Git commit: `feat(cycle2): implement WalletRepository in-memory store and transfers`
"""

import pytest
from campuspay.exceptions import (
    AccountNotFoundError,
    DuplicateAccountError,
    InsufficientFundsError,
)
from campuspay.wallet import Wallet
from campuspay.repository import WalletRepository


# ==============================================================================
# Task 2.1: Basic Persistence Tests (Student B)
# ==============================================================================

def test_add_and_get_wallet(empty_repo):
    """Verify storing and retrieving a wallet from the repository."""
    # TODO [Student B]:
    # 1. Create a Wallet w1 = Wallet("test.student", 3000, "standard")
    # 2. empty_repo.add_wallet(w1)
    # 3. retrieved = empty_repo.get_wallet("test.student")
    # 4. Assert retrieved.balance_cents == 3000
    # 5. Assert empty_repo.count() == 1
    pass


def test_add_duplicate_wallet_raises(empty_repo):
    """Verify that adding two wallets with the same student_id raises DuplicateAccountError."""
    # TODO [Student B]:
    # 1. Add w1 = Wallet("dup.student", 1000)
    # 2. with pytest.raises(DuplicateAccountError):
    #        empty_repo.add_wallet(Wallet("dup.student", 2000))
    pass


def test_get_nonexistent_wallet_raises(empty_repo):
    """Verify that querying an unknown student_id raises AccountNotFoundError."""
    # TODO [Student B]:
    # with pytest.raises(AccountNotFoundError):
    #     empty_repo.get_wallet("unknown.student")
    pass


# ==============================================================================
# Task 2.2: Transfer & Transaction Integrity Tests (Student B)
# ==============================================================================

def test_transfer_success(funded_repo):
    """Verify that a valid transfer moves money from sender to receiver accurately.

    funded_repo contains:
      - 'alice.epita' : 5000 cents
      - 'bob.epita'   : 2000 cents
    """
    # TODO [Student B]:
    # 1. Transfer 1500 cents from 'alice.epita' to 'bob.epita'
    # 2. Assert funded_repo.get_wallet('alice.epita').balance_cents == 3500
    # 3. Assert funded_repo.get_wallet('bob.epita').balance_cents == 3500
    pass


def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    """Verify ATOMICITY: When sender lacks funds, InsufficientFundsError is raised

    AND both accounts retain their EXACT original balance without deduction.
    """
    # TODO [Student B]:
    # 1. Record original balances: Alice = 5000, Bob = 2000
    # 2. Bob tries to transfer 9999 cents to Alice
    # 3. with pytest.raises(InsufficientFundsError):
    #        funded_repo.transfer("bob.epita", "alice.epita", 9999)
    # 4. CRUCIAL CHECK: Assert Bob STILL has 2000 cents (no partial debit!)
    # 5. CRUCIAL CHECK: Assert Alice STILL has 5000 cents
    pass


def test_transfer_negative_amount_raises(funded_repo):
    """Verify that transferring a negative or zero amount raises ValueError."""
    # TODO [Student B]:
    # with pytest.raises(ValueError, match="positive"):
    #     funded_repo.transfer("alice.epita", "bob.epita", -500)
    pass


def test_transfer_to_self_raises(funded_repo):
    """Verify that transferring to the exact same account raises ValueError."""
    # TODO [Student B]:
    # with pytest.raises(ValueError, match="same"):
    #     funded_repo.transfer("alice.epita", "alice.epita", 500)
    pass


def test_transfer_unknown_account_raises(funded_repo):
    """Verify that transferring from or to an unregistered account raises AccountNotFoundError."""
    # TODO [Student B]:
    # with pytest.raises(AccountNotFoundError):
    #     funded_repo.transfer("ghost.user", "alice.epita", 500)
    pass
