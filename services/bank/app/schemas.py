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
