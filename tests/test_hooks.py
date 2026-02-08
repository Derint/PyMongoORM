# tests/test_hooks.py
import pytest
from models.post import Post


@pytest.mark.asyncio
async def test_pre_validate_blocks_save():

    def validate_title(doc):
        if not doc.title:
            raise ValueError("title required")

    Post.pre("validate", validate_title)

    post = Post(content="no title", user_id="64f1c9e0c2e4e6a9a8e3d152")

    with pytest.raises(ValueError):
        await post.save()
