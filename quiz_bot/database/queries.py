import aiosqlite
from .db import DB_PATH

async def add_user(telegram_id: int, username: str, start_param: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (telegram_id, username, start_param) VALUES (?, ?, ?)",
            (telegram_id, username, start_param)
        )
        await db.commit()

async def save_result(user_id: int, total_score: int, result_category: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO test_results (user_id, total_score, result_category) VALUES (?, ?, ?)",
            (user_id, total_score, result_category)
        )
        await db.commit()
