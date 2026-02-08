# models/meter.py
from datetime import datetime
from typing import ClassVar
from pymongo import IndexModel, ASCENDING
from models.enum import ModelName
from mongo_orm.mongo_document import ODMDocument


class MeterReading(ODMDocument):
    meter_no: str
    date: str
    timestamp: datetime | None = None
    import_energy: float

    _model_name: ClassVar[ModelName] = ModelName.meter_readings
    _indexes: ClassVar[list[IndexModel]] = [
        IndexModel([("meter_no", ASCENDING), ("date", ASCENDING)], unique=True)
    ]

    class Meta:
        timestamps = True
