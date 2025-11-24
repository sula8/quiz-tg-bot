import aiosqlite
import os
import logging

DB_PATH = "quiz_bot.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Create users table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                start_param TEXT
            )
        """)
        
        # Migration: Add start_param column if it doesn't exist
        try:
            await db.execute("ALTER TABLE users ADD COLUMN start_param TEXT")
        except Exception:
            # Column likely already exists
            pass

        await db.execute("""
            CREATE TABLE IF NOT EXISTS test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                total_score INTEGER,
                result_category TEXT,
                completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(telegram_id)
            )
        """)
        await db.commit()

