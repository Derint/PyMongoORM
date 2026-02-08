# tests/test_queries.py
import pytest
from models.post import Post
from mongo_orm.global_hooks import GlobalHooks


@pytest.mark.asyncio
async def test_find_one_hooks():

    calls = []

    def global_pre(cls, query):
        calls.append("global")

    def model_pre(query):
        calls.append("model")

    GlobalHooks.pre("find_one", global_pre)
    Post.pre("find_one", model_pre)

    await Post.find_one(title="nothing")

    assert calls == ["global", "model"]
