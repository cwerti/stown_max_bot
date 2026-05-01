import os
from urllib import parse


class ConfigError(KeyError):
    def __init__(self, msg: str = "Не удалось выполнить операцию. Обратитесь к администратору!"):
        self.msg = msg

    def __str__(self):
        return self.msg

    def __repr__(self):
        return f'ConfigError("{self.msg}")'


class ConfigAbstract:
    @classmethod
    def ensure_configured(cls):
        attributes = cls.__dict__
        collected = {name: getattr(cls, name) for name in attributes if not callable(getattr(cls, name))}
        for name, v in collected.items():
            name: str
            if v is None and not name.startswith("_"):
                raise ConfigError(f"Variable {name} not found for config {cls.__name__}")


try:
    class AppConfig(ConfigAbstract):
        BOT_TOKEN = os.getenv("BOT_TOKEN")
        API_URL = os.getenv("API_URL", "https://stown.ooo/")
        MEASURES_URL = os.getenv("MEASURES_URL", "https://measures.stown.ooo/")
        POSTGRES_DATA_VOLUME = os.getenv("POSTGRES_DATA_VOLUME")
        STOWN_CLIENT_ID = os.getenv("STOWN_CLIENT_ID")
        STOWN_CLIENT_SECRET = os.getenv("STOWN_CLIENT_SECRET")
        STOWN_AUTH_URL = os.getenv("STOWN_AUTH_URL", "https://stown.ooo/o/token")
        TEST_PASSWORD = os.getenv("TEST_PASSWORD")

    class DBConfig(ConfigAbstract):
        DB_HOST = os.getenv("DB_HOST")
        DB_PORT = os.getenv("DB_PORT")
        DB_NAME = os.getenv("DB_NAME")
        DB_USER = os.getenv("DB_USER")
        DB_PASSWORD = os.getenv("DB_PASSWORD")

        @property
        def db_conn_str(self) -> str:
            """
            Строка подключения к БД с использованием синхронного драйвера.
            """
            return (
                f"postgresql://{self.DB_USER}:{parse.quote(self.DB_PASSWORD)}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )

        @property
        def async_db_conn_str(self) -> str:
            """
            Строка подключения к БД с использованием асинхронного драйвера.
            """
            return f"postgresql+asyncpg://{self.DB_USER}:{parse.quote(self.DB_PASSWORD)}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?ssl=disable"


    AppConfig.ensure_configured()
    DBConfig.ensure_configured()

    class Config(
        AppConfig,
        DBConfig
    ):
        pass
except KeyError as e:
    raise ConfigError(f"Unable to found environment variable {e!s}") from e

config = Config()