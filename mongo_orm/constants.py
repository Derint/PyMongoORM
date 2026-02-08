class _DBFields:
    CREATED_AT = "createdAt"
    UPDATED_AT = "updatedAt"

    def __setattr__(self, *_):
        raise AttributeError("Constants are read-only")


DBFields = _DBFields()
