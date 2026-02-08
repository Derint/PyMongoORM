from pydantic import BaseModel, field_validator
from pydantic_settings import BaseSettings
from models.enum import Mode


class AppConfig(BaseModel):
    prefix: str = ""
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = True
    mode: Mode
    timezone: str


class MongoConfig(BaseModel):
    url: str
    db_name: str


class JWTConfig(BaseModel):
    secret: str
    access_exp_minutes: int
    refresh_exp_days: int


class CacheConfig(BaseModel):
    std_ttl: int
    check_period: int


class LoggingConfig(BaseModel):
    file_size_mb: int
    backup_count: int

    @field_validator("file_size_mb", mode="before")
    def validate_file_size(cls, v):
        return int(v)


class Settings(BaseSettings):
    # ---- app ----
    APP_PREFIX: str = ""
    HOST: str
    PORT: int
    DEBUG: bool
    MODE: Mode
    TIMEZONE: str

    # ---- db ----
    MONGO_URL: str
    MONGO_DB_NAME: str

    # ---- jwt ----
    JWT_SECRET: str
    JWT_ACCESS_EXPIRATION_MINUTES: int
    JWT_REFRESH_EXPIRATION_DAYS: int

    # ---- cache ----
    CACHE_STDTTL: int
    CACHE_CHECK_PERIOD: int

    # ---- logging ----
    LOG_FILE_SIZE: int  # MB
    BACKUP_COUNT: int

    class Config:
        extra = "allow"
