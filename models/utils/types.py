from bson import ObjectId
from pydantic_core import core_schema


class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, _source, _handler):

        return core_schema.no_info_before_validator_function(
            cls.validate,
            core_schema.is_instance_schema(ObjectId),
        )

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return v
        return ObjectId(v)
