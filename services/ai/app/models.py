from pgvector.sqlalchemy import Vector
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

EMBED_DIM = 768  # nomic-embed-text turns any text into 768 numbers


class DocChunk(Base):
    __tablename__ = "doc_chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(200))  # which article it came from
    content: Mapped[str] = mapped_column(Text)        # the chunk's text
    embedding = mapped_column(Vector(EMBED_DIM))      # its meaning, as numbers
