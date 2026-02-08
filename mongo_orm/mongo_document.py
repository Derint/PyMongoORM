from mongo_orm.query import QueryMixin
from mongo_orm.plugins.timestamp import timestamp_plugin

from .base import MongoDocument
from .persistence import PersistenceMixin

from .casting import QueryCastingMixin


class ODMDocument(
    MongoDocument,
    PersistenceMixin,
    QueryCastingMixin,
    QueryMixin,
):
    pass


ODMDocument.plugin(timestamp_plugin)


# Logging aggregation pipeline before execution
def log_aggregate(payload):
    # payload now contains pipeline and model name
    pipeline = payload.get("pipeline")
    model_name = payload.get("model_name")
    print(f"[{model_name}] Executing aggregation with pipeline:", pipeline)


def log_aggregate_result(payload, result):
    model_name = payload.get("model_name")
    print(f"[{model_name}] Aggregation result:", result)


# Register pre and post hooks for aggregate
ODMDocument.pre("aggregate", log_aggregate)
ODMDocument.post("aggregate", log_aggregate_result)
