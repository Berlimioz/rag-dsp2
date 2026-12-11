"""Preloaded objects for the interactive console.

Usage:
    uv run python -m asyncio
    >>> exec(open("scripts/console.py").read())
    >>> await session.execute(text("select 1"))

No `await` in this file: `exec` rejects top-level await.
"""

import asyncio  # noqa: F401

from sqlalchemy import func, select, text  # noqa: F401
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: F401

from rag_dsp2.crud.conversations import (  # noqa: F401
    all_conversations,
    create_conversation,
    create_message,
)
from rag_dsp2.db.models import Base, Conversation, Message  # noqa: F401
from rag_dsp2.db.session import LocalSession, create_tables, engine  # noqa: F401

session = LocalSession()
print(
    "ready: session, engine, Base, Conversation, Message, select, text, crud functions"
)
