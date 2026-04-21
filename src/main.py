import asyncio
from aiogram import Bot, Dispatcher
from src.config import BOT_TOKEN, logger
from src.bot.handlers import router


async def main():
    logger.info("Инициализация бота...")
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(router)

    logger.info("Бот успешно запущен и ждет команды!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

