"""SQLite-backed usage tracking."""
import time
from datetime import datetime

import aiosqlite

from .config import settings


class UsageTracker:
    def __init__(self):
        self.db_path = settings.DB_PATH

    async def _init_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS usage (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    api_key TEXT,
                    timestamp REAL,
                    model TEXT,
                    endpoint TEXT,
                    prompt_tokens INTEGER,
                    completion_tokens INTEGER,
                    latency_ms INTEGER,
                    status_code INTEGER
                )
            """)
            await db.commit()

    async def log_request(self, api_key: str, model: str, endpoint: str, prompt_tokens: int, completion_tokens: int, latency_ms: int, status_code: int):
        await self._init_db()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO usage (api_key, timestamp, model, endpoint, prompt_tokens, completion_tokens, latency_ms, status_code) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (api_key, time.time(), model, endpoint, prompt_tokens, completion_tokens, latency_ms, status_code)
            )
            await db.commit()

    async def get_usage_by_key(self, api_key: str, since: float = 0):
        await self._init_db()
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT COUNT(*), SUM(prompt_tokens), SUM(completion_tokens) FROM usage WHERE api_key = ? AND timestamp > ?",
                (api_key, since)
            ) as cursor:
                row = await cursor.fetchone()
                return {"total_requests": row[0] or 0, "total_prompt_tokens": row[1] or 0, "total_completion_tokens": row[2] or 0}

    async def get_usage_summary(self, since: float = 0):
        await self._init_db()
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT api_key, COUNT(*), SUM(prompt_tokens + completion_tokens) FROM usage WHERE timestamp > ? GROUP BY api_key",
                (since,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [{"api_key": r[0], "requests": r[1], "tokens": r[2]} for r in rows]
