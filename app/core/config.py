import os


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
        API_URL = os.getenv("API_URL")
        MEASURES_URL = os.getenv("MEASURES_URL")
        POSTGRES_DATA_VOLUME = os.getenv("POSTGRES_DATA_VOLUME")

    class DBConfig(ConfigAbstract):
        DB_HOST = os.getenv("DB_HOST")
        DB_PORT = os.getenv("DB_PORT")
        DB_NAME = os.getenv("DB_NAME")
        DB_USER = os.getenv("DB_USER")
        DB_PASSWORD = os.getenv("DB_PASSWORD")

    AppConfig.ensure_configured()
    DBConfig.ensure_configured()

except KeyError as e:
    raise ConfigError(f"Unable to found environment variable {e!s}") from e
