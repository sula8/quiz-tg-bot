from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

def build_question_keyboard(options):
    builder = InlineKeyboardBuilder()
    for option in options:
        builder.button(
            text=option['text'],
            callback_data=f"ans_{option['score']}"
        )
    builder.adjust(1)
    return builder.as_markup()

def build_start_test_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="Начать тест", callback_data="start_test")
    return builder.as_markup()
