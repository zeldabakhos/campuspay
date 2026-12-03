"""Shared PyTest fixtures for the CampusPay test suite.

Author / Owner: Student B (Cycle 2 Lead)
"""

import pytest
from campuspay.wallet import Wallet
from campuspay.repository import WalletRepository


@pytest.fixture
def empty_repo():
    """Provides a fresh, empty WalletRepository for each test function.

    TODO [Student B - Cycle 2]:
    1. Instantiate a new WalletRepository.
    2. yield the repository instance to the test.
    3. In teardown (after yield), call repo.clear() to guarantee zero state leakage.
    """
    repo = WalletRepository()
    yield repo
    repo.clear()


@pytest.fixture
def funded_repo(empty_repo):
    """Provides a repository pre-populated with two test wallets.

    Accounts:
        - "alice.epita" : 5000 cents (50.00€), profile="boursier"
        - "bob.epita"   : 2000 cents (20.00€), profile="standard"

    TODO [Student B - Cycle 2]:
    1. Create the two Wallet instances.
    2. Add them to empty_repo using empty_repo.add_wallet().
    3. yield the funded repository to the test.
    """
    # Once Wallet and add_wallet are implemented, uncomment and complete:
    # alice = Wallet(student_id="alice.epita", balance_cents=5000, profile="boursier")
    # bob = Wallet(student_id="bob.epita", balance_cents=2000, profile="standard")
    # empty_repo.add_wallet(alice)
    # empty_repo.add_wallet(bob)
    yield empty_repo
