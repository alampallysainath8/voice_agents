"""Pytest fixtures providing an isolated seeded SQLite database per test."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import pytest_asyncio

from backend.app.db.seed import seed_database
from backend.app.db.session import close_db, configure_database, get_db_context, init_db


@pytest_asyncio.fixture
async def isolated_db(tmp_path: Path) -> AsyncIterator[None]:
    db_file = tmp_path / "test_novamart.db"
    configure_database(f"sqlite+aiosqlite:///{db_file.as_posix()}")
    await init_db()
    async with get_db_context() as session:
        await seed_database(session)
    yield
    await close_db()

