from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from app import llm, models
from app.assistant import PaymentIntent, parse_payment
from app.config import settings
from app.db import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Mini-UPI AI Help Centre", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

SYSTEM_PROMPT = """You are the friendly Mini-UPI help assistant.
You will be given help articles about Mini-UPI and a customer question.
The customer may use different words than the articles. Work out what they mean,
then answer using the information in the articles.
Answer in 2-4 short sentences, speaking directly to the customer.
Only if the articles contain nothing related to the question, reply:
"Sorry, I don't know that. Please contact support." """


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


def split_into_chunks(markdown: str) -> list[str]:
    """One chunk per paragraph, each starting with the article title for context."""
    lines = markdown.strip().splitlines()
    title = lines[0].lstrip("# ").strip()
    body = "\n".join(lines[1:])
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
    return [f"{title}\n{p}" for p in paragraphs]


@app.get("/health")
def health():
    return {"status": "ok", "service": "ai"}


@app.post("/ingest")
def ingest(db: Session = Depends(get_db)):
    """PHASE A: read the help docs, embed every chunk, store it (replaces old chunks)."""
    db.execute(delete(models.DocChunk))
    count = 0
    for path in sorted(Path(settings.docs_dir).glob("*.md")):
        for chunk in split_into_chunks(path.read_text()):
            vector = llm.embed(f"search_document: {chunk}")
            db.add(models.DocChunk(source=path.name,
                   content=chunk, embedding=vector))
            count += 1
    db.commit()
    return {"chunks": count}


@app.post("/ask")
def ask(q: Question, db: Session = Depends(get_db)):
    """PHASE B: find the most relevant chunks, then let the LLM answer from them."""
    q_vector = llm.embed(f"search_query: {q.question}")
    chunks = db.scalars(
        select(models.DocChunk)
        .order_by(models.DocChunk.embedding.cosine_distance(q_vector))
        .limit(3)
    ).all()

    context = "\n\n".join(f"[{c.source}]\n{c.content}" for c in chunks)
    answer = llm.chat(
        SYSTEM_PROMPT, f"Help articles:\n{context}\n\nQuestion: {q.question}")
    return {"answer": answer, "sources": sorted({c.source for c in chunks})}


@app.post("/assistant/parse", response_model=PaymentIntent)
def assistant_parse(question: Question):
    try:
        return parse_payment(question.question)
    except ValidationError:
        raise HTTPException(
            status_code=422, detail="Could not understand that payment") from None
    except httpx.HTTPError:
        raise HTTPException(
            status_code=503, detail="AI service unavailable") from None
