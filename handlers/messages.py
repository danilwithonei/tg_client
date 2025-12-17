# import logging
# from aiogram import Router, F
# from aiogram.types import Message

# router = Router()
# logger = logging.getLogger(__name__)


# @router.message(F.photo)
# async def photo_handler(message: Message):
#     await message.answer("📸 Фото получено!")


# @router.message(F.video)
# async def video_handler(message: Message):
#     await message.answer("🎬 Видео получено!")


# @router.message(F.video_note)
# async def video_note_handler(message: Message):
#     await message.answer("⏺️ Видеокружок получен!")


# @router.message(F.text)
# async def text_handler(message: Message):
#     user = f"@{message.from_user.username or message.from_user.id}"
#     text_preview = message.text[:50] + "..." if len(message.text) > 50 else message.text
#     logger.debug(f"{user}: {text_preview}")
#     await message.answer("Текст получен")
