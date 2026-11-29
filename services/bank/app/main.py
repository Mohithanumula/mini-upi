from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import models
from app.db import Base, engine, get_db
from app.schemas import AccountCreate, AccountOut


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Mini-UPI Bank Service", lifespan=lifespan)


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
