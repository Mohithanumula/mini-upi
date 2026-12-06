from pydantic import BaseModel, Field


class PaymentRequest(BaseModel):
    payer_vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    payee_vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    amount_cents: int = Field(gt=0)
