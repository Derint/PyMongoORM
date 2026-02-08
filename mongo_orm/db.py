# mongo_odm/db.py

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from config.config import config
from mongo_orm.collections import CollectionRegistry
from pymongo.errors import ServerSelectionTimeoutError, AutoReconnect

collections: CollectionRegistry | None = None


async def check_connection(db):
    """Check if MongoDB is connected."""
    try:
        await db.command("ping")
        print("✅ MongoDB Connected Successfully")
        return True
    except (ServerSelectionTimeoutError, AutoReconnect) as e:
        print(f"[MongoDB Error] Could not connect: {str(e)}")
        return False
    except Exception as e:
        print(f"[MongoDB Fatal Error] Unexpected exception: {str(e)}")
        return False


async def init_db():
    global collections

    client = AsyncIOMotorClient(config.mongo.url)
    db = client.get_database(config.mongo.db_name)

    sync_client = MongoClient(config.mongo.url)
    sync_db = sync_client.get_database(config.mongo.db_name)

    collections = CollectionRegistry(db, sync_db)
    await check_connection(db)


def get_client() -> AsyncIOMotorClient:
    if not collections:
        raise RuntimeError("DB not initialized")
    return collections._async_db.client
