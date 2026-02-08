# models/post.py
from datetime import datetime
from typing import ClassVar
from models.enum import ModelName
from models.utils.types import PyObjectId
from pymongo import IndexModel, ASCENDING
from mongo_orm.mongo_document import ODMDocument
from mongo_orm.utils.util import utc_now


class Post(ODMDocument):
    title: str | None = None
    content: str
    user_id: PyObjectId
    created_at: datetime | None = None
    updated_at: datetime | None = None

    _model_name: ClassVar[ModelName] = ModelName.posts
    _indexes: ClassVar[list[IndexModel]] = [IndexModel([("user_id", ASCENDING)])]

    class Meta:
        timestamps = True


## Hooks
def log_query(query):
    print("Executing find_one with query:", query)


def log_result(query, result):
    print("Query result:", result)


def normalize_title(doc):
    if doc.title:
        doc.title = doc.title.strip().title()


def block_empty_content(doc):
    if not doc.content:
        raise ValueError("Post content cannot be empty")


def touch_updated_at(payload):
    payload.setdefault("update", {})
    payload["update"].setdefault("$set", {})
    payload["update"]["$set"]["updated_at"] = utc_now()


# Post.pre("find_one", log_query)
# Post.post("find_one", log_result)

# Post.pre("find", log_query)
# Post.post("find", log_result)


Post.pre("validate", normalize_title)
Post.pre("validate", block_empty_content)

Post.pre("update", touch_updated_at)
