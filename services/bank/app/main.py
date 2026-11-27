from fastapi import FastAPI

app = FastAPI(title="Mini-UPI Bank Service")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"service": "bank", "message": "Welcome to Mini-UPI 💸", "docs": "/docs"}
