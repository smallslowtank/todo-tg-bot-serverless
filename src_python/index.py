import json
import logging

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from routers import router as main_router
from config import settings

logger = logging.getLogger()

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
    # установить уровень в INFO
    #logging.getLogger().setLevel(logging.INFO)
    logger.info(f"{settings.BOT_LOG_NAME} start")
    request_body_dict = json.loads(event["messages"][0]["details"]["message"]["body"])
    await dp.feed_webhook_update(bot=bot, update=request_body_dict)
    logger.info(f"{settings.BOT_LOG_NAME} stop")
    return {"statusCode": 200}
