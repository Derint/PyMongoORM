from pymongo import ASCENDING, DESCENDING


class QuerySet:
    def __init__(self, model, mongo_filter: dict):
        self.model = model
        self.filter = mongo_filter
        self._sort = None
        self._limit = None
        self._skip = None
        self._session = None

    # ------------------ chaining ------------------
    def sort(self, field: str):
        direction = DESCENDING if field.startswith("-") else ASCENDING
        name = field.lstrip("-")
        self._sort = [(name, direction)]
        return self

    def limit(self, n: int):
        self._limit = n
        return self

    def skip(self, n: int):
        self._skip = n
        return self

    def session(self, session):
        """Set an optional MongoDB session for this QuerySet."""
        self._session = session
        return self

    # ------------------ read methods ------------------
    async def all(self):
        await self.model._run_pre_query("find", self.filter)

        # cast filter before querying
        query = self.model._cast_query(self.filter)

        cursor = self.model.collection().find(query, session=self._session)

        if self._sort:
            cursor = cursor.sort(self._sort)
        if self._skip:
            cursor = cursor.skip(self._skip)
        if self._limit:
            cursor = cursor.limit(self._limit)

        docs = await cursor.to_list(length=self._limit)
        result = [self.model(**d) for d in docs]

        await self.model._run_post_query("find", query, result)
        return result

    async def one(self):
        self._limit = 1
        res = await self.all()
        return res[0] if res else None

    async def first(self):
        query = self.model._cast_query(self.filter)
        cursor = self.model.collection().find(query, session=self._session)
        if self._sort:
            cursor = cursor.sort(self._sort)
        doc = await cursor.to_list(length=1)
        return self.model(**doc[0]) if doc else None

    async def count(self) -> int:
        query = self.model._cast_query(self.filter)
        return await self.model.collection().count_documents(
            query, session=self._session
        )

    async def exists(self) -> bool:
        query = self.model._cast_query(self.filter)
        return (
            await self.model.collection().count_documents(query, session=self._session)
        ) > 0

    async def distinct(self, field_name: str):
        query = self.model._cast_query(self.filter)
        return await self.model.collection().distinct(
            field_name, query, session=self._session
        )

    async def aggregate(
        self,
        pipeline: list[dict],
        *,
        allow_disk_use: bool = True,
        collation=None,
    ):
        """
        Run aggregation on the model's collection.
        """
        payload = {
            "pipeline": pipeline,
            "model_name": getattr(self.model, "_model_name", "Unknown"),
        }

        await self.model._run_pre_query("aggregate", payload)

        # Build kwargs for aggregate
        agg_kwargs = {
            "allowDiskUse": allow_disk_use,
            "collation": collation,
            # "session": self._session,
        }

        cursor = self.model.collection().aggregate(
            pipeline, **{k: v for k, v in agg_kwargs.items() if v is not None}
        )

        result = await cursor.to_list()

        await self.model._run_post_query("aggregate", payload, result)
        return result

    def __await__(self):
        return self.all().__await__()
