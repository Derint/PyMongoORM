from models.app_config import (
    AppConfig,
    LoggingConfig,
    MongoConfig,
    JWTConfig,
    CacheConfig,
    Settings,
)
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"

settings = Settings(_env_file=ENV_PATH)


class Config:
    app: AppConfig
    mongo: MongoConfig
    jwt: JWTConfig
    cache: CacheConfig
    logging: LoggingConfig


config = Config()

config.app = AppConfig(
    prefix=settings.APP_PREFIX,
    host=settings.HOST,
    port=settings.PORT,
    debug=settings.DEBUG,
    mode=settings.MODE,
    timezone=settings.TIMEZONE,
)

config.mongo = MongoConfig(
    url=settings.MONGO_URL,
    db_name=settings.MONGO_DB_NAME,
)

config.jwt = JWTConfig(
    secret=settings.JWT_SECRET,
    access_exp_minutes=settings.JWT_ACCESS_EXPIRATION_MINUTES,
    refresh_exp_days=settings.JWT_REFRESH_EXPIRATION_DAYS,
)

config.cache = CacheConfig(
    std_ttl=settings.CACHE_STDTTL,
    check_period=settings.CACHE_CHECK_PERIOD,
)


config.logging = LoggingConfig(
    file_size_mb=settings.LOG_FILE_SIZE,
    backup_count=settings.BACKUP_COUNT,
)
