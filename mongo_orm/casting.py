from bson import ObjectId
from datetime import datetime
from typing import Union, get_origin, get_args
from dateutil.parser import parse

from models.utils.types import PyObjectId


class QueryCastingMixin:
    @staticmethod
    def _cast_to_objectid(annotation, value):
        origin = get_origin(annotation)
        args = get_args(annotation)

        if annotation in (ObjectId, PyObjectId):
            return ObjectId(value) if isinstance(value, str) else value

        if origin is Union:
            for arg in args:
                if arg in (ObjectId, PyObjectId):
                    return ObjectId(value) if isinstance(value, str) else value

        return value

    @classmethod
    def _cast_query(cls, query: dict) -> dict:
        casted = {}

        for key, value in query.items():

            field = cls.model_fields.get(key) or cls.model_fields.get("_id")
            ann = field.annotation if field else None

            if ann:
                value = cls._cast_to_objectid(ann, value)
                if ann is datetime and isinstance(value, str):
                    value = parse(value)

            casted["_id" if key == "id" else key] = value

        return casted

    @classmethod
    def _build_query(cls, filter: dict | None, kwargs: dict) -> dict:
        q = {}
        if filter:
            q.update(filter)
        q.update(kwargs)
        return cls._cast_query(q)

    @classmethod
    def _cast_pipeline(cls, pipeline):
        casted = []
        for stage in pipeline:
            if "$match" in stage:
                stage["$match"] = cls._cast_query(stage["$match"])
            casted.append(stage)
        return casted
