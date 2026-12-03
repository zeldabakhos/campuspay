"""Wallet data models and student discount logic."""

from dataclasses import dataclass
from typing import Literal

from campuspay.exceptions import InvalidProfileError, NegativeBalanceError

VALID_PROFILES = ("standard", "boursier")


@dataclass
class Wallet:
    """Represents a student CampusPay wallet account.

    Attributes:
        student_id: Unique string identifier for the student (e.g. 'alice.smith').
        balance_cents: Non-negative balance in euro cents (e.g. 1500 for 15.00€).
        profile: Student category, either 'standard' or 'boursier'.

    Raises:
        NegativeBalanceError: If balance_cents < 0.
        InvalidProfileError: If profile is not in VALID_PROFILES.
    """
    student_id: str
    balance_cents: int
    profile: str = "standard"

    def __post_init__(self) -> None:
        # TODO [Student B - Cycle 1]: Implement validation checks!
        # 1. If balance_cents < 0 -> raise NegativeBalanceError
        # 2. If profile not in VALID_PROFILES -> raise InvalidProfileError
        raise NotImplementedError("Student B: implement __post_init__ validation in Cycle 1!")


def calculate_discount(amount_cents: int, profile: str) -> int:
    """Calculates the discount in cents to be subtracted from a purchase amount.

    Rules:
        - If amount_cents < 0: raise ValueError("Amount cannot be negative")
        - If profile == 'boursier': 20% discount (round to nearest integer cent)
        - If profile == 'standard': 0 cents discount (no discount)
        - If profile is not recognized: raise InvalidProfileError

    Args:
        amount_cents: Initial price in euro cents.
        profile: Student profile type ('standard' or 'boursier').

    Returns:
        Discount amount in cents.
    """
    # TODO [Student B - Cycle 1]: Implement discount calculation!
    raise NotImplementedError("Student B: implement calculate_discount in Cycle 1!")
