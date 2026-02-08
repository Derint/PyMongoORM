# tests/test_registry.py
from mongo_orm.model_registry import ModelRegistry
from models.post import Post


def test_model_registered():
    assert ModelRegistry.get("posts") is Post
