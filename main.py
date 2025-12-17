from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import settings
from handlers import commands, messages, media_handler
from utils.logger import setup_logger

logger = setup_logger()


async def main():
    logger.info("🚀 Запуск бота...")

    storage = MemoryStorage()
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher(storage=storage)

    dp.include_router(commands.router)
    # dp.include_router(messages.router)
    dp.include_router(media_handler.router)

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.exception("❌ Критическая ошибка при запуске бота")
    finally:
        await bot.session.close()
        await storage.close()
        logger.info("🛑 Бот остановлен")


if __name__ == "__main__":
    import asyncio

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Бот остановлен пользователем")
