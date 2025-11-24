from aiogram import Router, types
from aiogram.filters import Command
from quiz_bot.database.queries import add_user
from quiz_bot.key_boards.builders import build_start_test_keyboard

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message, command: Command = None):
    # Extract start parameter if present
    start_param = command.args if command and command.args else None
    
    await add_user(message.from_user.id, message.from_user.username, start_param)
    
    # Notify admin
    from quiz_bot.utils.notifications import notify_admin
    user_info = f"@{message.from_user.username}" if message.from_user.username else f"ID: {message.from_user.id}"
    
    notify_text = f"🔔 <b>User</b>\nUser {user_info} started the bot."
    if start_param:
        notify_text += f"\nParam: <code>{start_param}</code>"
        
    await notify_admin(message.bot, notify_text)

    await message.answer(
        "Привет! Пройди наш психологический тест и узнай больше о себе.",
        reply_markup=build_start_test_keyboard()
    )
