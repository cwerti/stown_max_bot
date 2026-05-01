import asyncio
import logging
from maxo import Bot, Dispatcher
from maxo.fsm.storages.memory import MemoryStorage
from maxo.fsm.key_builder import DefaultKeyBuilder
from maxo.dialogs import setup_dialogs
from maxo.transport.long_polling import LongPolling

from app.core.config import AppConfig
from app.core.middlewares import DbSessionMiddleware
from app.handlers.registration import router as registration_router, registration_dialog
from app.handlers.houses import router as houses_router, houses_dialog

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    bot = Bot(AppConfig.BOT_TOKEN)
    key_builder = DefaultKeyBuilder(with_destiny=True)
    dp = Dispatcher(
        storage=MemoryStorage(key_builder=key_builder),
        key_builder=key_builder
    )

    # Регистрация мидлвари для прокидывания сессии БД
    # Обрати внимание: мидлварь регистрируется на конкретные типы событий
    dp.message_created.middleware.outer(DbSessionMiddleware())
    dp.bot_started.middleware.outer(DbSessionMiddleware())
    dp.message_callback.middleware.outer(DbSessionMiddleware())

    # Включение роутеров и диалогов
    dp.include(registration_router)
    dp.include(registration_dialog)
    dp.include(houses_router)
    dp.include(houses_dialog)

    # Важно: setup_dialogs вызывается ПОСЛЕ включения диалогов в роутер
    setup_dialogs(dp)

    logger.info("Бот запущен...")
    try:
        await LongPolling(dp).start(bot)
    finally:
        await bot.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен.")
