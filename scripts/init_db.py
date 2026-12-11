"""Create the database tables.

Usage:
    uv run python scripts/init_db.py

`asyncio.run` is the bridge from sync to async: it opens an event loop, runs
the coroutine to completion, then closes the loop. It is the only legal way
to await something from module level.
"""

import asyncio

from rag_dsp2.db.session import create_tables

if __name__ == "__main__":
    asyncio.run(create_tables())
    print("tables created")
