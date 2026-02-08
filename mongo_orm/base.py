from collections import defaultdict
from pydantic import BaseModel, Field, PrivateAttr
from bson import ObjectId
from typing import Callable, ClassVar, Optional, Set
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo.collection import Collection
import logging
from models.enum import ModelName
import mongo_orm.db as db
from mongo_orm.global_hooks import GlobalHooks
from mongo_orm.model_registry import ModelRegistry


class MongoDocument(BaseModel):
    model_config = {
        "arbitrary_types_allowed": True,
        "populate_by_name": True,
        "validate_assignment": True,
        "str_strip_whitespace": True,
        "coerce_numbers_to_str": True,
    }

    # ----- class config -----
    _model_name: ClassVar[ModelName]
    _collection: ClassVar[AsyncIOMotorCollection | None] = None
    _sync_collection: ClassVar[Collection | None] = None
    _indexes_created: ClassVar[bool] = False
    _plugins: ClassVar[list] = []

    # ----- runtime -----
    _dirty: Set[str] = PrivateAttr(default_factory=set)

    # ----- logging -----
    _logger: ClassVar[Optional[logging.Logger]] = None
    _enable_logging: ClassVar[bool] = False

    # ----- fields -----
    id: ObjectId | None = Field(default=None, alias="_id")

    # --- hooks ---
    _pre_hooks: ClassVar[dict[str, list[Callable]]] = defaultdict(list)
    _post_hooks: ClassVar[dict[str, list[Callable]]] = defaultdict(list)

    class Meta:
        timestamps = False

    def to_dict(self, **kwargs):
        return self.model_dump(**kwargs)

    # ---------- logging ----------
    @classmethod
    def set_logger(cls, logger: logging.Logger, enable: bool = True):
        cls._logger = logger
        cls._enable_logging = enable

    @classmethod
    def log(cls, msg: str, level=logging.INFO):
        if cls._logger and cls._enable_logging:
            cls._logger.log(level, msg)

    # ---------- binding ----------
    @classmethod
    def collection(cls) -> AsyncIOMotorCollection:
        if cls._collection is None:
            cls._bind()
        return cls._collection

    @classmethod
    def sync_collection(cls) -> Collection:
        if cls._sync_collection is None:
            cls._bind()
        return cls._sync_collection

    @classmethod
    def _bind(cls):
        if db.collections is None:
            raise RuntimeError(
                "Database not initialized. Call init_db() before using models."
            )

        if not hasattr(cls, "_model_name"):
            raise RuntimeError(f"{cls.__name__} missing _model_name")

        cls._collection = db.collections.async_col(cls._model_name)
        cls._sync_collection = db.collections.sync_col(cls._model_name)

        if hasattr(cls, "_indexes") and not cls._indexes_created:
            cls._sync_collection.create_indexes(cls._indexes)
            cls._indexes_created = True

    @classmethod
    def plugin(cls, plugin_fn):
        cls._plugins.append(plugin_fn)

    # ---------- hook registration ----------
    @classmethod
    def pre(cls, event: str, fn: Callable):
        cls._pre_hooks[event].append(fn)

    @classmethod
    def post(cls, event: str, fn: Callable):
        cls._post_hooks[event].append(fn)

    # ---------- hook execution ----------
    @classmethod
    async def _run_pre_query(cls, event: str, payload):
        for fn in GlobalHooks.get_pre(event):
            out = fn(cls, payload)
            if callable(getattr(out, "__await__", None)):
                await out

        for fn in cls._pre_hooks.get(event, []):
            out = fn(payload)
            if callable(getattr(out, "__await__", None)):
                await out

    @classmethod
    async def _run_post_query(cls, event: str, query: dict, result=None):
        for fn in cls._post_hooks.get(event, []):
            out = fn(query, result)
            if callable(getattr(out, "__await__", None)):
                await out

    ## ---------- document hooks ---------- ##
    async def _run_pre_doc(self, event: str):
        # global first
        for fn in GlobalHooks.get_pre(event):
            out = fn(self)
            if callable(getattr(out, "__await__", None)):
                await out

        # then model-specific
        for fn in self._pre_hooks.get(event, []):
            out = fn(self)
            if callable(getattr(out, "__await__", None)):
                await out

    async def _run_post_doc(self, event: str, result=None):
        # model-specific first
        for fn in self._post_hooks.get(event, []):
            out = fn(self, result)
            if callable(getattr(out, "__await__", None)):
                await out

        # then global
        for fn in GlobalHooks.get_post(event):
            out = fn(self, result)
            if callable(getattr(out, "__await__", None)):
                await out

    @classmethod
    async def _run_pre_update(cls, payload: dict):
        # global hooks
        for fn in GlobalHooks.get_pre("update"):
            out = fn(cls, payload)
            if callable(getattr(out, "__await__", None)):
                await out

        # model hooks
        for fn in cls._pre_hooks.get("update", []):
            out = fn(payload)
            if callable(getattr(out, "__await__", None)):
                await out

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

        if cls.__name__ == "MongoDocument":
            return

        # isolate hook lists per model
        cls._pre_hooks = defaultdict(
            list, {k: list(v) for k, v in cls._pre_hooks.items()}
        )
        cls._post_hooks = defaultdict(
            list, {k: list(v) for k, v in cls._post_hooks.items()}
        )
        if hasattr(cls, "Meta") and hasattr(cls.Meta, "collection"):
            ModelRegistry.register(cls)

        # apply plugins
        for plugin in MongoDocument._plugins:
            plugin(cls)
        if hasattr(cls, "_model_name"):
            ModelRegistry.register(cls)
