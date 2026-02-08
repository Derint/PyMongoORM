# main.py
import asyncio

from bson import ObjectId

from config.logger import get_logger
from models.post import Post
from models.user import User
from models.meter import MeterReading
from mongo_orm.db import init_db
from mongo_orm.model_registry import ModelRegistry
from mongo_orm.session import with_transaction


# logger = get_logger("ODM")
# MongoDocument.set_logger(logger, enable=True)


async def create_post(session=None):
    post = Post(title="Hello", content="World", user_id="64f1c9e0c2e4e6a9a8e3d152")
    await post.save(session=session)  # your save can accept session
    return post


async def main():

    await init_db()

    # post = await with_transaction(create_post)
    # print("Created post:", post.id)
    # # ---- User example ----
    # user = User(name="Cleo", email="cleo@example.com", age="22")  # auto-converted
    # await user.save()

    # await asyncio.sleep(5)

    # user.age = 23
    # await user.save()

    # print(user.to_dict())

    # ---- Meter example ----
    # reading = MeterReading(meter_no=1234522341, date="2025-05-01", import_energy=12.5)
    # await reading.save()

    # reading.import_energy += 1.5
    # await reading.save()

    # print(reading.to_dict())

    # my_user = await User.find_one({"email": "cleo@example.com"})

    # print(f"Hello {my_user.name}, you are {my_user.age}")

    # my_user.age += 5
    # await my_user.save()
    # my_user = await User.find_one(id="6986bb1ed981508db3170eb1")
    # meter = await MeterReading.find_one(import_energy="14.0")
    # print(meter)
    # post = await Post.find_one(user_id="64f1c9e0c2e4e6a9a8e3d152")

    # post = await Post.find({"title": "Hello ODM"}).one()
    # print(post)

    # post_cnt = await Post.find().sort("-created_at").count()
    # print("Total Posts: ", post_cnt)
    user_id = "64f1c9e0c2e4e6a9a8e3d152"
    pipeline = [
        {"$match": {"user_id": ObjectId(user_id)}},
        # {"$group": {"_id": None, "total": {"$sum": 1}}},
    ]

    results = await Post.aggregate(pipeline, allow_disk_use=True)

    # for post in posts:
    #     print(post.title, post)

    # one_post = await Post.find_one({"user_id": "64f1c9e0c2e4e6a9a8e3d123"})
    # print("one_post::", one_post)
    # user = User.find_one_sync(id="6986bb1ed981508db3170eb1")
    # print(user)
    # # await user.delete()


if __name__ == "__main__":
    # print("Running Migrations...")
    asyncio.run(main())
