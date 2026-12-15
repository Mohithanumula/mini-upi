from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from app import models
from app.config import settings
from app.db import Base, engine, get_db
from app.schemas import PaymentRequest


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Mini-UPI Switch", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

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


def payment_result(payment: models.Payment) -> dict:
    """The reply we send back for a payment."""
    return {
        "id": payment.id,
        "status": payment.status,
        "payer_vpa": payment.payer_vpa,
        "payee_vpa": payment.payee_vpa,
        "amount_cents": payment.amount_cents,
    }


@app.post("/payments")
def make_payment(
    data: PaymentRequest,
    idempotency_key: str = Header(),
    db: Session = Depends(get_db),
):

    existing = db.scalar(
        select(models.Payment).where(
            models.Payment.idempotency_key == idempotency_key
        )
    )
    if existing:
        return payment_result(existing)

    if data.payer_vpa == data.payee_vpa:
        raise HTTPException(status_code=400, detail="Cannot pay yourself")

    payer_bank = resolve_bank_url(data.payer_vpa)
    payee_bank = resolve_bank_url(data.payee_vpa)

    # 1. Remember this payment BEFORE moving any money
    payment = models.Payment(
        idempotency_key=idempotency_key,
        payer_vpa=data.payer_vpa,
        payee_vpa=data.payee_vpa,
        amount_cents=data.amount_cents,
        status="PENDING",
    )
    db.add(payment)
    try:
        db.commit()
    except IntegrityError:
        # The same key arrived at the exact same moment → the database blocked it
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Payment already in progress") from None

    debit_body = {
        "vpa": data.payer_vpa,
        "counterparty_vpa": data.payee_vpa,
        "amount_cents": data.amount_cents,
        "reference": idempotency_key,

    }
    credit_body = {
        "vpa": data.payee_vpa,
        "counterparty_vpa": data.payer_vpa,
        "amount_cents": data.amount_cents,
        "reference": idempotency_key,
    }
    refund_body = {
        "vpa": data.payer_vpa,
        "counterparty_vpa": data.payee_vpa,
        "amount_cents": data.amount_cents,
        "reference": idempotency_key,
    }

    # 2. DEBIT the payer
    try:
        debit = httpx.post(f"{payer_bank}/internal/debit",
                           json=debit_body, timeout=5)
    except httpx.RequestError:
        payment.status = "FAILED"
        db.commit()
        raise HTTPException(
            status_code=503, detail="Payer bank unavailable") from None

    if debit.status_code != 201:
        payment.status = "FAILED"
        db.commit()
        raise HTTPException(status_code=debit.status_code,
                            detail=debit.json()["detail"])

    # 3. CREDIT the payee
    try:
        credit = httpx.post(f"{payee_bank}/internal/credit",
                            json=credit_body, timeout=5)
        credit_ok = credit.status_code == 201
    except httpx.RequestError:
        credit_ok = False

    if not credit_ok:
        # 3b. REVERSAL ↩️
        httpx.post(f"{payer_bank}/internal/credit",
                   json=refund_body, timeout=5)
        payment.status = "REVERSED"
        db.commit()
        raise HTTPException(
            status_code=502,
            detail="Payee bank unavailable. Payment reversed, money returned.",
        )

    # 4. Success!
    payment.status = "SUCCESS"
    db.commit()
    return payment_result(payment)


def bank_has(bank_url: str, reference: str, status: str) -> bool:
    """Does this bank have a receipt with this reference and status?"""
    receipts = httpx.get(
        f"{bank_url}/internal/transactions/{reference}", timeout=5).json()
    return any(r["status"] == status for r in receipts)


@app.post("/reconcile")
def reconcile(db: Session = Depends(get_db)):
    """Find PENDING payments and settle them, based on what the banks actually did."""
    pending = db.scalars(
        select(models.Payment).where(models.Payment.status == "PENDING")
    ).all()

    results = []
    for payment in pending:
        payer_bank = resolve_bank_url(payment.payer_vpa)
        payee_bank = resolve_bank_url(payment.payee_vpa)
        key = payment.idempotency_key

        debited = bank_has(payer_bank, key, "DEBITED")
        credited = bank_has(payee_bank, key, "CREDITED")

        if not debited:
            payment.status = "FAILED"
        elif credited:
            payment.status = "SUCCESS"
        else:
            # Money left the payer but never arrived → refund ↩️
            httpx.post(
                f"{payer_bank}/internal/credit",
                json={
                    "vpa": payment.payer_vpa,
                    "counterparty_vpa": payment.payee_vpa,
                    "amount_cents": payment.amount_cents,
                    "reference": f"{key}-refund",
                },
                timeout=5,
            )
            payment.status = "REVERSED"

        db.commit()
        results.append({"idempotency_key": key, "status": payment.status})

    return {"reconciled": results}
