from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AccountCreate(BaseModel):
    holder_name: str = Field(min_length=1, max_length=100)
    vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    initial_balance_cents: int = Field(ge=0)


class AccountOut(BaseModel):
    id: int
    vpa: str
    holder_name: str
    balance_cents: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransferCreate(BaseModel):
    """What the user sends to make a payment."""
    payer_vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    payee_vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    amount_cents: int = Field(gt=0)


class TransactionOut(BaseModel):
    """The receipt we send back."""
    id: int
    payer_vpa: str
    payee_vpa: str
    amount_cents: int
    status: str
    reference: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MoneyMovement(BaseModel):
    """A debit or credit request from the switch."""
    vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    counterparty_vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    amount_cents: int = Field(gt=0)
    reference: str | None = None
