# mongo_odm/model_registry.py
from typing import Type, Dict
from models.enum import ModelName


class ModelRegistry:
    _by_name: Dict[str, Type] = {}
    _by_enum: Dict[ModelName, Type] = {}

    @classmethod
    def register(cls, model: Type):
        if hasattr(model, "Meta") and hasattr(model.Meta, "collection"):
            cls._by_name[model.Meta.collection] = model

        if hasattr(model, "_model_name"):
            cls._by_enum[model._model_name] = model

    @classmethod
    def get_by_name(cls, name: str) -> Type | None:
        return cls._by_name.get(name)

    @classmethod
    def get(cls, name: str):
        return cls.get_by_name(name)

    @classmethod
    def get_by_enum(cls, model_name: ModelName) -> Type | None:
        return cls._by_enum.get(model_name)

    @classmethod
    def all(cls) -> Dict[str, Type]:
        return dict(cls._by_name)

    @classmethod
    def clear(cls):
        cls._by_name.clear()
        cls._by_enum.clear()
