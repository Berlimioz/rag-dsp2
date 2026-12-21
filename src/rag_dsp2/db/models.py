import uuid
from datetime import datetime
from decimal import Decimal

from pgvector.sqlalchemy import VECTOR
from sqlalchemy import DateTime, ForeignKey, Index, Numeric, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from rag_dsp2.schemas.usage import RequestUsage


class Base(DeclarativeBase):
    """Declarative root. It lives HERE and nowhere else: `session.py` imports
    it from this module for its `create_all`. Two competing `Base` classes
    means no table gets created."""


class Conversation(Base):
    __tablename__ = "conversations"

    # UUID because this id is returned to the client in the HTTP response.
    # `default` takes the function, not its result (`uuid.uuid4` without
    # parentheses): SQLAlchemy calls it on flush, once per row.
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    # `timezone=True` -> timestamptz. `server_default` -> Postgres sets the
    # time, not Python.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # `order_by` guarantees the history replayed to Claude is in order.
    # ASYNC WARNING: never read `conversation.messages` without loading it
    # explicitly (`selectinload`) — lazy loading emits SQL behind your back
    # and raises MissingGreenlet.
    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.id",
    )


class Message(Base):
    __tablename__ = "messages"

    # Auto-incremented integer: this id stays internal, it never leaves the API.
    id: Mapped[int] = mapped_column(primary_key=True)

    # `ondelete` is the SQL constraint (Postgres deletes the child rows); the
    # `cascade` declared on Conversation is its ORM counterpart (SQLAlchemy
    # emits the DELETEs itself). Both, at two different layers.
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE")
    )

    role: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Usage: filled in on assistant messages, left NULL on user ones.
    # The `| None` in the annotation is enough to make the column nullable.
    input_tokens: Mapped[int | None]
    output_tokens: Mapped[int | None]
    cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")

    def extract_usage(self) -> RequestUsage:
        return RequestUsage(
            input_tokens=self.input_tokens,
            output_tokens=self.output_tokens,
            cost=self.cost,
        )

    def claude_message_params(self) -> dict:
        return {"role": self.role, "content": self.content}


class Chunk(Base):
    __tablename__ = "chunks"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    reference: Mapped[str] = mapped_column(Text, unique=True)
    embedding: Mapped[list[float]] = mapped_column(VECTOR(1024))

    index: Mapped[int | None]  # position among the unit's chunks, in reading order
    citation: Mapped[str] = mapped_column(
        Text
    )  # the unit's citation line, copied for display
    text: Mapped[str] = mapped_column(Text)  # the legal text, lead-ins restored

    def to_s(self) -> str:
        return f"[reference: {self.reference}] {self.citation}\n{self.text}"


Index(
    "ix_chunks_embedding_hnsw",
    Chunk.embedding,
    postgresql_using="hnsw",
    postgresql_with={"m": 16, "ef_construction": 64},
    postgresql_ops={"embedding": "vector_cosine_ops"},
)
