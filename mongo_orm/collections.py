from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.database import Database
from models.enum import ModelName


class CollectionRegistry:
    def __init__(self, async_db: AsyncIOMotorDatabase, sync_db: Database):
        self._async_db = async_db
        self._sync_db = sync_db

    def async_col(self, model: ModelName):
        return self._async_db[model.value]

    def sync_col(self, model: ModelName):
        return self._sync_db[model.value]
