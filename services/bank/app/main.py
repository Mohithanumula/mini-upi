from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models  # noqa: F401
from app.db import Base, engine, get_db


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
