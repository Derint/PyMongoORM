from .queryset import QuerySet


class QueryMixin:
    @classmethod
    def find(cls, filter: dict | None = None, **kwargs):
        mongo_filter = cls._build_query(filter, kwargs)
        return QuerySet(cls, mongo_filter)

    @classmethod
    async def find_one(cls, filter: dict | None = None, **kwargs):
        mongo_filter = cls._build_query(filter, kwargs)
        return await QuerySet(cls, mongo_filter).one()

    @classmethod
    async def aggregate(
        cls,
        pipeline: list[dict],
        *,
        session=None,
        allow_disk_use: bool = False,
        collation=None,
    ):
        """
        Run aggregation directly on the model class without needing `.find()`.
        """
        qs = QuerySet(cls, mongo_filter={})
        if session:
            qs.session(session)
        return await qs.aggregate(
            pipeline,
            allow_disk_use=allow_disk_use,
            collation=collation,
        )
