from bson import ObjectId
from mongo_orm.constants import DBFields
from mongo_orm.utils.util import utc_now


class PersistenceMixin:
    def _apply_timestamps(self, is_insert: bool):
        if not getattr(self.Meta, "timestamps", False):
            return

        now = utc_now()
        fields = self.model_fields.keys()

        if is_insert and DBFields.CREATED_AT in fields:
            self.created_at = now
            self._dirty.add(DBFields.CREATED_AT)

        if DBFields.UPDATED_AT in fields:
            self.updated_at = now
            self._dirty.add(DBFields.UPDATED_AT)

    async def save(self, session=None):
        await self._run_pre_doc("validate")
        await self._run_pre_doc("save")

        self._apply_timestamps(is_insert=self.id is None)

        data = self.to_dict(exclude_unset=True)

        if self.id is None:
            result = await self.collection().insert_one(data, session=session)
            inserted_id = result.inserted_id
            if isinstance(inserted_id, ObjectId):
                self.id = inserted_id
        else:
            await self.collection().update_one(
                {"_id": self.id}, {"$set": data}, session=session
            )

        self._dirty.clear()
        await self._run_post_doc("save", self)
        return self

    async def delete(self, session=None):
        if not self.id:
            raise ValueError("Unsaved document")
        await self.__class__.collection().delete_one({"_id": self.id}, session=session)
        self.id = None

    @classmethod
    async def delete_many(cls, filter: dict, session=None):
        query = cls._build_query(filter, {})
        cls.log(f"delete_many {query}")
        return await cls._collection.delete_many(query, session=session)

    @classmethod
    async def update_one(cls, filter: dict, update: dict, session=None, **options):
        payload = {
            "filter": cls._build_query(filter, {}),
            "update": update,
            "options": options,
        }

        await cls._run_pre_update(payload)

        if not any(k.startswith("$") for k in payload["update"]):
            payload["update"] = {"$set": payload["update"]}

        cls.log(f"update_one {payload}")
        return await cls.collection().update_one(
            payload["filter"],
            payload["update"],
            session=session,
            **payload["options"],
        )

    @classmethod
    async def bulk_write(cls, operations, session=None):
        for op in operations:
            if hasattr(op, "filter"):
                op.filter = cls._build_query(op.filter, {})
        cls.log(f"bulk_write ops={len(operations)}")
        return await cls._collection.bulk_write(operations, session=session)
