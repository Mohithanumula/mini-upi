"""The only file that talks to the AI models. Swap providers here."""
import httpx

from app.config import settings


def embed(text: str) -> list[float]:
    """Turn text into a vector (a list of 768 numbers)."""
    res = httpx.post(
        f"{settings.ollama_url}/api/embed",
        json={"model": settings.embed_model, "input": text},
        timeout=60,
    )
    res.raise_for_status()
    return res.json()["embeddings"][0]


def chat(system: str, user: str) -> str:
    """Ask the chat model a question and return its answer."""
    res = httpx.post(
        f"{settings.ollama_url}/api/chat",
        json={
            "model": settings.chat_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "options": {"temperature": 0},
        },
        timeout=120,
    )
    res.raise_for_status()
    return res.json()["message"]["content"]
