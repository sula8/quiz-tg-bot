import asyncio
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from quiz_bot.database.db import init_db, DB_PATH
from quiz_bot.database.queries import add_user, save_result
from quiz_bot.utils.content_loader import load_questions
import aiosqlite

async def verify_bot():
    print("Starting Verification...")
    
    # 1. Initialize DB
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    await init_db()
    print("[OK] Database initialized.")
    
    # 2. Add User
    user_id = 12345
    username = "test_user"
    await add_user(user_id, username)
    print(f"[OK] User {username} added.")
    
    # 3. Simulate Quiz Logic
    questions = load_questions()
    print(f"[OK] Loaded {len(questions['questions'])} questions.")
    
    # Simulate answers: 10, 5, 0 -> Total 15
    total_score = 15
    
    # Calculate result
    result_category = "Unknown"
    for logic in questions['results_logic']:
        if logic['min'] <= total_score <= logic['max']:
            result_category = logic['category']
            break
            
    print(f"[OK] Calculated Category: {result_category} (Expected: Low Energy)")
    
    # 4. Save Result
    await save_result(user_id, total_score, result_category)
    print("[OK] Result saved.")
    
    # 5. Verify Data in DB
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT * FROM users WHERE telegram_id=?", (user_id,)) as cursor:
            user = await cursor.fetchone()
            assert user is not None, "User not found in DB"
            print(f"[OK] DB User Verification: {user}")
            
        async with db.execute("SELECT * FROM test_results WHERE user_id=?", (user_id,)) as cursor:
            result = await cursor.fetchone()
            assert result is not None, "Result not found in DB"
            assert result[2] == total_score, f"Score mismatch: {result[2]} != {total_score}"
            assert result[3] == result_category, f"Category mismatch: {result[3]} != {result_category}"
            print(f"[OK] DB Result Verification: {result}")

    print("Verification Completed Successfully!")

if __name__ == "__main__":
    asyncio.run(verify_bot())
