import httpx
from pydantic import BaseModel, Field

from app.config import settings


class PaymentIntent(BaseModel):
    payee_vpa: str = Field(pattern=r"^[a-z0-9.]+@bank[AB]$")
    amount_cents: int = Field(gt=0, le=50000)


PARSE_PROMPT = (
    "Extract a payment from the user's request. Reply only with JSON with keys "
    "payee_vpa (format name@bankA or name@bankB) and amount_cents (integer, euros times 100)."
)


def ask_json(system: str, user: str) -> str:
    response = httpx.post(
        f"{settings.ollama_url}/api/chat",
        json={
            "model": settings.chat_model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["message"]["content"]


def parse_payment(text: str) -> PaymentIntent:
    raw = ask_json(PARSE_PROMPT, text)
    return PaymentIntent.model_validate_json(raw)
