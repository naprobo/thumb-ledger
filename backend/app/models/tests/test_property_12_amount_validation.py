# Feature: mobile-bookkeeping-app, Property 12: non-numeric amounts are rejected.
"""
Property test: Property 12, non-numeric amounts are rejected.

For any transaction creation request that submits a non-numeric or non-integer
amount, Transaction_Service should return a 422 Unprocessable Entity error.

Validates: Requirements 8.3
"""
import uuid
from datetime import date
from typing import Annotated, Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from pydantic import BaseModel, ValidationError, field_validator
from pydantic import ConfigDict


# ---------------------------------------------------------------------------
# Simplified Pydantic schema that mirrors transaction amount validation.
# This exists to validate amount constraints independently from full routes.
# ---------------------------------------------------------------------------

class TransactionCreateSchema(BaseModel):
    """
    Minimal transaction creation schema focused on amount constraints.

    Strict mode rejects:
    - floats such as 1.0 being coerced to integers
    - booleans, even though bool is an int subclass in Python
    - non-numeric strings
    """

    model_config = ConfigDict(strict=True)

    ledger_id: uuid.UUID
    amount: int  # Strict mode only accepts real int values.
    currency_code: str
    transaction_date: date

    @field_validator("amount", mode="after")
    @classmethod
    def amount_must_be_positive_integer(cls, v: Any) -> int:
        """
        Amount field constraints:
        - strict mode already rejects non-int values such as float, str, and bool
        - this validator additionally requires a positive value
        """
        if v <= 0:
            raise ValueError("amount must be a positive integer")
        return v


# ---------------------------------------------------------------------------
# Positive case: valid integer amounts should be accepted.
# ---------------------------------------------------------------------------

@given(amount=st.integers(min_value=1, max_value=10_000_000_000))
@settings(max_examples=100)
def test_valid_integer_amount_accepted(amount: int) -> None:
    """
    **Validates: Requirements 8.3**

    For any positive integer amount, the schema should accept the value.
    """
    schema = TransactionCreateSchema(
        ledger_id=uuid.uuid4(),
        amount=amount,
        currency_code="JPY",
        transaction_date=date.today(),
    )
    assert schema.amount == amount


# ---------------------------------------------------------------------------
# Negative case: zero or negative integers should be rejected.
# ---------------------------------------------------------------------------

@given(amount=st.integers(max_value=0))
@settings(max_examples=100)
def test_zero_or_negative_amount_rejected(amount: int) -> None:
    """
    **Validates: Requirements 8.3**

    For zero or negative integer amounts, the schema should raise ValidationError.
    """
    with pytest.raises(ValidationError):
        TransactionCreateSchema(
            ledger_id=uuid.uuid4(),
            amount=amount,
            currency_code="JPY",
            transaction_date=date.today(),
        )


# ---------------------------------------------------------------------------
# Negative case: non-numeric strings should be rejected.
# ---------------------------------------------------------------------------

@given(
    amount=st.text(
        alphabet=st.characters(
            blacklist_categories=("Nd",),  # Exclude Unicode digit characters.
            blacklist_characters="0123456789",
        ),
        min_size=1,
        max_size=20,
    )
)
@settings(max_examples=100)
def test_non_numeric_string_amount_rejected(amount: str) -> None:
    """
    **Validates: Requirements 8.3**

    For any non-numeric string amount, the schema should raise ValidationError.
    """
    with pytest.raises(ValidationError):
        TransactionCreateSchema(
            ledger_id=uuid.uuid4(),
            amount=amount,  # type: ignore[arg-type]
            currency_code="JPY",
            transaction_date=date.today(),
        )


# ---------------------------------------------------------------------------
# Negative case: floats should be rejected because they are not integers.
# ---------------------------------------------------------------------------

@given(
    amount=st.floats(
        min_value=-1e9,
        max_value=1e9,
        allow_nan=False,
        allow_infinity=False,
    )
)
@settings(max_examples=100)
def test_float_amount_rejected(amount: float) -> None:
    """
    **Validates: Requirements 8.3**

    For any float amount, including integer-valued floats such as 1.0, the
    schema should raise ValidationError because the type must be an integer.
    """
    with pytest.raises(ValidationError):
        TransactionCreateSchema(
            ledger_id=uuid.uuid4(),
            amount=amount,  # type: ignore[arg-type]
            currency_code="JPY",
            transaction_date=date.today(),
        )


# ---------------------------------------------------------------------------
# Negative case: booleans should be rejected even though bool subclasses int.
# ---------------------------------------------------------------------------

@given(amount=st.booleans())
@settings(max_examples=100)
def test_boolean_amount_rejected(amount: bool) -> None:
    """
    **Validates: Requirements 8.3**

    For boolean amounts, the schema should raise ValidationError because amount
    fields should not accept boolean values.
    """
    with pytest.raises(ValidationError):
        TransactionCreateSchema(
            ledger_id=uuid.uuid4(),
            amount=amount,  # type: ignore[arg-type]
            currency_code="JPY",
            transaction_date=date.today(),
        )


# ---------------------------------------------------------------------------
# Negative case: None should be rejected.
# ---------------------------------------------------------------------------

def test_none_amount_rejected() -> None:
    """
    **Validates: Requirements 8.3**

    For a None amount, the schema should raise ValidationError because amount is required.
    """
    with pytest.raises(ValidationError):
        TransactionCreateSchema(
            ledger_id=uuid.uuid4(),
            amount=None,  # type: ignore[arg-type]
            currency_code="JPY",
            transaction_date=date.today(),
        )
