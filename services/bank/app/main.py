from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session

from app import models
from app.config import settings
from app.db import Base, engine, get_db
from app.schemas import AccountCreate, AccountOut, MoneyMovement, TransactionOut, TransferCreate


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Mini-UPI Bank Service", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    """Is the service running?"""
    return {"status": "ok"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    """Can the service reach the database?"""
    db.execute(text("SELECT 1"))
    return {"status": "ready", "database": "connected"}


@app.get("/")
def root():
    return {"service": "bank", "message": "Welcome to Mini-UPI 💸", "docs": "/docs"}


@app.post("/accounts", response_model=AccountOut, status_code=201)
def create_account(data: AccountCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(models.Account).where(
        models.Account.vpa == data.vpa))

    if existing:
        raise HTTPException(status_code=409, detail="VPA already exists")

    if data.vpa.split("@")[1] != settings.bank_code:
        raise HTTPException(
            status_code=400, detail="VPA must belong to this bank")

    account = models.Account(
        vpa=data.vpa,
        holder_name=data.holder_name,
        balance_cents=data.initial_balance_cents,
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


@app.get("/accounts/{vpa}", response_model=AccountOut)
def get_account(vpa: str, db: Session = Depends(get_db)):
    account = db.scalar(select(models.Account).where(
        models.Account.vpa == vpa))

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return account


@app.post("/transfers", response_model=TransactionOut, status_code=201)
def create_transfer(data: TransferCreate, db: Session = Depends(get_db)):
    # 1. Can't pay yourself
    if data.payer_vpa == data.payee_vpa:
        raise HTTPException(status_code=400, detail="Cannot pay yourself")

    # 2. Find both accounts and LOCK them 🔒
    payer = db.scalar(
        select(models.Account)
        .where(models.Account.vpa == data.payer_vpa)
        .with_for_update()
    )
    payee = db.scalar(
        select(models.Account)
        .where(models.Account.vpa == data.payee_vpa)
        .with_for_update()
    )
    if payer is None or payee is None:
        raise HTTPException(status_code=404, detail="Account not found")

    # 3. Enough money?
    if payer.balance_cents < data.amount_cents:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    # 4. Move the money
    payer.balance_cents -= data.amount_cents
    payee.balance_cents += data.amount_cents

    # 5. Write the receipt 🧾
    txn = models.Transaction(
        payer_vpa=data.payer_vpa,
        payee_vpa=data.payee_vpa,
        amount_cents=data.amount_cents,
        status="SUCCESS",
    )
    db.add(txn)

    # 6. Save EVERYTHING together (all or nothing 🤝)
    db.commit()
    db.refresh(txn)
    return txn


@app.get("/accounts/{vpa}/transactions", response_model=list[TransactionOut])
def get_transactions(vpa: str, db: Session = Depends(get_db)):
    account = db.scalar(select(models.Account).where(
        models.Account.vpa == vpa))
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    transactions = db.scalars(
        select(models.Transaction)
        .where(or_(models.Transaction.payer_vpa == vpa, models.Transaction.payee_vpa == vpa))
        .order_by(models.Transaction.created_at.desc())
    ).all()

    return transactions


@app.post("/internal/debit", response_model=TransactionOut, status_code=201)
def debit(data: MoneyMovement, db: Session = Depends(get_db)):
    """Take money OUT of an account at this bank (called by the switch)."""
    # Already done this payment? Return the same receipt and don't debit again
    if data.reference:
        done = db.scalar(
            select(models.Transaction).where(
                models.Transaction.reference == data.reference,
                models.Transaction.status == "DEBITED",
            )
        )
        if done:
            return done
    account = db.scalar(
        select(models.Account)
        .where(models.Account.vpa == data.vpa)
        .with_for_update()
    )
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")

    if account.balance_cents < data.amount_cents:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    account.balance_cents -= data.amount_cents

    txn = models.Transaction(
        payer_vpa=data.vpa,
        payee_vpa=data.counterparty_vpa,
        amount_cents=data.amount_cents,
        status="DEBITED",
        reference=data.reference,
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@app.post("/internal/credit", response_model=TransactionOut, status_code=201)
def credit(data: MoneyMovement, db: Session = Depends(get_db)):
    """Put money INTO an account at this bank (called by the switch)."""
    # Already done this payment? Return the same receipt and don't credit again
    if data.reference:
        done = db.scalar(
            select(models.Transaction).where(
                models.Transaction.reference == data.reference,
                models.Transaction.status == "CREDITED",
            )
        )
        if done:
            return done

    account = db.scalar(
        select(models.Account)
        .where(models.Account.vpa == data.vpa)
        .with_for_update()
    )
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")

    account.balance_cents += data.amount_cents

    txn = models.Transaction(
        payer_vpa=data.counterparty_vpa,
        payee_vpa=data.vpa,
        amount_cents=data.amount_cents,
        status="CREDITED",
        reference=data.reference,
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@app.get("/internal/transactions/{reference}", response_model=list[TransactionOut])
def get_by_reference(reference: str, db: Session = Depends(get_db)):
    """All receipts at this bank for one payment reference (used by the switch)."""
    transactions = db.scalars(
        select(models.Transaction)
        .where(models.Transaction.reference == reference)
        .order_by(models.Transaction.created_at.desc())
    ).all()

    return transactions
