# tests/test_update.py
import pytest
from models.post import Post


@pytest.mark.asyncio
async def test_update_hook_and_set():

    payloads = []

    def pre_update(payload):
        payloads.append(payload)
        payload["update"]["updated_by"] = "system"

    Post.pre("update", pre_update)

    post = Post(title="A", content="B", user_id="64f1c9e0c2e4e6a9a8e3d152")
    await post.save()

    await Post.update_one({"_id": post.id}, {"title": "C"})

    saved = await Post.find_one(id=post.id)

    assert saved.title == "C"
    assert saved.updated_by == "system"
