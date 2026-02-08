# models/user.py
from datetime import datetime
from typing import ClassVar
from models.enum import ModelName
from pymongo import IndexModel, ASCENDING
from mongo_orm.mongo_document import ODMDocument


class User(ODMDocument):
    name: str
    email: str
    age: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    _model_name: ClassVar[ModelName] = ModelName.users

    _indexes: ClassVar[list[IndexModel]] = [
        IndexModel([("email", ASCENDING)], unique=True)
    ]

    class Meta:
        timestamps = True
