import json
import logging

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from routers import router as main_router
from config import settings

logger = logging.getLogger(__name__)

bot = Bot(
    token=settings.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher()
dp.include_router(main_router)


async def handler(event: dict, _: object) -> dict:
    """
    Точка входа в функцию
    """
    # по умолчанию в Cloud Functions уровень логгирования WARNING
    # установить уровень в INFO для всего приложения в Cloud Functions
    #logging.getLogger().setLevel(logging.INFO)
    settings.configure_logging()
    logger.info("%s start", settings.BOT_LOG_NAME)
    request_body_dict = json.loads(event["messages"][0]["details"]["message"]["body"])
    await dp.feed_webhook_update(bot=bot, update=request_body_dict)
    logger.info("%s stop", settings.BOT_LOG_NAME)
    return {"statusCode": 200}
