import logging
import ydb.iam
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    BOT_TOKEN: str  # токен телеграм бота

    TG_ID: int  # идентификатор пользователя в телеграм

    CLOUD_ID: str  # идентификатор облака, в котором находится БД

    DB_ID: str  # идентификатор БД

    BOT_LOG_NAME: str = "__ToDo_Bot__" # имя бота для логов

    # yql+ydb_async асинхронный диалект
    @property
    def YDB_CS(self) -> str:
        return f"yql+ydb_async://ydb.serverless.yandexcloud.net:2135//ru-central1/{self.CLOUD_ID}/{self.DB_ID}"

    # параметры подключения
    # для авторизации в БД используются метаданные сервисного аккаунта
    # от имени которого запускается функция
    @property
    def ARGS(self) -> dict:
        return {
            "_add_declare_for_yql_stmt_vars": True,
            "connect_args": {
                "protocol": "grpcs",
                "credentials": ydb.iam.MetadataUrlCredentials(),
            },
        }
    
    # настройка формата логирования для всего приложения в Cloud Functions
    def configure_logging(self) -> None:
        root_handler = logging.getLogger().handlers[0]
        root_handler.setFormatter(logging.Formatter(
            "[%(asctime)s.%(msecs)03d] %(module)10s:%(lineno)-3d %(levelname)-7s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))


settings = Settings() # type: ignore
