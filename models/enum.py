from enum import Enum
from pydantic import BaseModel as PydanticBaseModel


class ModelName(str, Enum):
    users = "sample_users"
    meter_readings = "sample_meter_readings"
    posts = "sample_posts"


class ROLES(str, Enum):
    USER = "user"
    ADMINISTRATOR = "administrator"
    GENERATOR = "generator"
    CONSUMER = "consumer"
    SYSTEM = "system"
    ADMIN = "admin"
    MODERATOR = "moderator"


class ACCOUNT_STATUS(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"  # add others if needed


class TokenTypes(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"


class Mode(str, Enum):
    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"
