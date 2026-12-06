import httpx
from fastapi import FastAPI, HTTPException

from app.config import settings
from app.schemas import PaymentRequest
app = FastAPI(title="Mini-UPI Switch")

# The switch's "phone book": bank code → bank address
BANKS = {
    "bankA": settings.bank_a_url,
    "bankB": settings.bank_b_url,
}


def resolve_bank_url(vpa: str) -> str:
    """Given a VPA, return the bank's URL."""
    try:
        bank_code = vpa.split("@")[1]
    except IndexError:
        raise HTTPException(
            status_code=400, detail="Invalid VPA format") from None

    if bank_code not in BANKS:
        raise HTTPException(status_code=404, detail="Bank not found")

    return BANKS[bank_code]


@app.get("/health")
def health():
    return {"status": "ok", "service": "switch"}


@app.get("/resolve/{vpa}")
def resolve(vpa: str):
    """Which bank does this VPA belong to? (useful for testing)"""
    return {"vpa": vpa, "bank_url": resolve_bank_url(vpa)}


@app.post("/payments")
def make_payment(data: PaymentRequest):
    if data.payer_vpa == data.payee_vpa:
        raise HTTPException(status_code=400, detail="Cannot pay yourself")

    # 1. Work out which banks are involved
    payer_bank = resolve_bank_url(data.payer_vpa)
    payee_bank = resolve_bank_url(data.payee_vpa)

    # 2. DEBIT the payer at their bank
    debit = httpx.post(
        f"{payer_bank}/internal/debit",
        json={
            "vpa": data.payer_vpa,
            "counterparty_vpa": data.payee_vpa,
            "amount_cents": data.amount_cents,
        },
        timeout=5,
    )
    if debit.status_code != 201:
        # Pass the bank's error on (e.g. "Insufficient funds")
        raise HTTPException(status_code=debit.status_code,
                            detail=debit.json()["detail"])

    # 3. CREDIT the payee at their bank
    try:
        credit = httpx.post(
            f"{payee_bank}/internal/credit",
            json={
                "vpa": data.payee_vpa,
                "counterparty_vpa": data.payer_vpa,
                "amount_cents": data.amount_cents,
            },
            timeout=5,
        )
        credit_ok = credit.status_code == 201
    except httpx.RequestError:
        credit_ok = False  # Bank B didn't answer at all

    if not credit_ok:
        # 3b. REVERSAL: give the money back to the payer ↩️

        httpx.post(
            f"{payer_bank}/internal/credit",
            json={
                "vpa": data.payer_vpa,
                "counterparty_vpa": data.payee_vpa,
                "amount_cents": data.amount_cents,
            },
            timeout=5,
        )

        raise HTTPException(
            status_code=502,
            detail="Payee bank unavailable. Payment reversed, money returned.",
        )
    # 4. Done!
    return {
        "status": "SUCCESS",
        "payer_vpa": data.payer_vpa,
        "payee_vpa": data.payee_vpa,
        "amount_cents": data.amount_cents,
    }
