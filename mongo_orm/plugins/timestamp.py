from mongo_orm.constants import DBFields
from mongo_orm.utils.util import utc_now


def timestamp_plugin(model_cls):
    """
    This runs ONCE when the model class is created
    """

    # ---------- pre save ----------
    async def pre_save(doc):
        now = utc_now()

        if getattr(doc.Meta, "timestamps", False):
            if doc.id is None and hasattr(doc, DBFields.CREATED_AT):
                doc.created_at = now

            if hasattr(doc, DBFields.UPDATED_AT):
                doc.updated_at = now

    # ---------- pre update ----------
    async def pre_update(payload: dict):
        if not getattr(model_cls.Meta, "timestamps", False):
            return

        payload.setdefault("update", {})
        payload["update"].setdefault("$set", {})
        payload["update"]["$set"][DBFields.UPDATED_AT] = utc_now()

    # register hooks
    model_cls.pre("save", pre_save)
    model_cls.pre("update", pre_update)
