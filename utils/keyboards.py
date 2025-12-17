from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_action_keyboard() -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="✅ Обработать")]], resize_keyboard=True, one_time_keyboard=True
    )
    return keyboard
