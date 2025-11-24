import os
import logging
from aiogram import Bot

from aiogram.types import Message

async def notify_admin(bot: Bot, text: str) -> Message | None:
    """
    Sends a notification message to the configured admin group chat.
    Returns the sent Message object or None if failed.
    """
    group_chat_id = os.getenv("GROUP_CHAT_ID")
    if not group_chat_id:
        logging.warning("GROUP_CHAT_ID not set in environment variables. Notification skipped.")
        return None

    try:
        return await bot.send_message(chat_id=group_chat_id, text=text, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Failed to send notification to group {group_chat_id}: {e}")
        return None

async def edit_admin_message(bot: Bot, message_id: int, text: str):
    """
    Edits an existing message in the admin group chat.
    """
    group_chat_id = os.getenv("GROUP_CHAT_ID")
    if not group_chat_id:
        return

    try:
        await bot.edit_message_text(chat_id=group_chat_id, message_id=message_id, text=text, parse_mode="HTML")
    except Exception as e:
        # Ignore "message is not modified" errors as they are harmless
        if "message is not modified" not in str(e):
            logging.error(f"Failed to edit notification in group {group_chat_id}: {e}")
