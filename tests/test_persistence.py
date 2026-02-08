# tests/test_persistence.py
import pytest
from models.post import Post


@pytest.mark.asyncio
async def test_timestamps():

    post = Post(
        title="Hi",
        content="There",
        user_id="64f1c9e0c2e4e6a9a8e3d152",
    )

    await post.save()

    assert post.created_at is not None

    old_updated = post.updated_at
    post.title = "Updated"
    await post.save()

    assert post.updated_at != old_updated
