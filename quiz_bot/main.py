import asyncio
import logging
import os
import socket
from datetime import datetime
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from quiz_bot.database.db import init_db
from quiz_bot.handlers import common, quiz_flow, admin

load_dotenv()

async def send_startup_notification(bot: Bot):
    """Send startup notification to the first admin."""
    admin_ids = os.getenv("ADMIN_IDS", "").split(",")
    if not admin_ids or not admin_ids[0]:
        return
    
    try:
        admin_id = int(admin_ids[0].strip())
        hostname = socket.gethostname()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        message = f"🚀 <b>Бот запущен</b>\n\n"
        message += f"🖥 Сервер: <code>{hostname}</code>\n"
        message += f"⏰ Время: <code>{timestamp}</code>"
        
        await bot.send_message(admin_id, message, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Failed to send startup notification: {e}")

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Initialize Database
    await init_db()
    
    bot = Bot(token=os.getenv("BOT_TOKEN"))
    dp = Dispatcher(storage=MemoryStorage())
    
    dp.include_router(common.router)
    dp.include_router(quiz_flow.router)
    dp.include_router(admin.router)
    
    # Send startup notification
    await send_startup_notification(bot)
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

