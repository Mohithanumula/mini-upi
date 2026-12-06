from fastapi import FastAPI, HTTPException

from app.config import settings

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
