from collections import defaultdict
from typing import Callable


class GlobalHooks:
    _pre = defaultdict(list)
    _post = defaultdict(list)

    @classmethod
    def pre(cls, event: str, fn: Callable):
        cls._pre[event].append(fn)

    @classmethod
    def post(cls, event: str, fn: Callable):
        cls._post[event].append(fn)

    @classmethod
    def get_pre(cls, event: str):
        return cls._pre.get(event, [])

    @classmethod
    def get_post(cls, event: str):
        return cls._post.get(event, [])
