# # tests/conftest.py
# import asyncio
# import pytest
# from mongo_odm.db import init_db
# import mongo_odm.db as db


# @pytest.fixture(scope="session")
# def event_loop():
#     loop = asyncio.get_event_loop()
#     yield loop
#     loop.close()


# @pytest.fixture(autouse=True)
# async def mongo():
#     await init_db()
#     yield
#     # cleanup
#     for col in db.collections._sync_db.list_collection_names():
#         db.collections._sync_db[col].delete_many({})

# tests/conftest.py
import pytest
from unittest.mock import AsyncMock, MagicMock
import mongo_orm.db as db


@pytest.fixture(autouse=True)
def mock_db():
    class FakeCollections:
        def async_col(self, name):
            col = AsyncMock()
            col.find_one.return_value = None
            return col

        def sync_col(self, name):
            return MagicMock()

    db.collections = FakeCollections()
    yield
    db.collections = None
