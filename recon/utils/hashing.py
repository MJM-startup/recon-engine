from __future__ import annotations

import hashlib
from typing import Any

import orjson

_DIGEST_SIZE = 16 

def digest(*parts: Any)->str :
    payload = orjson.dumps(list(parts),option=orjson.OPT_SORT_KEYS,default=str)
    return hashlib.blake2b(payload,digest_size=_DIGEST_SIZE).hexdigest()

def cache_key(module: str, operation: str, *args: Any, **kwargs: Any) -> str:
    # args: Accepts any additional positional arguments as a tuple.
    # kwargs: Accepts an indefinite number of keyword arguments as a dictionary.
    return digest("cashe", module, operation, args, kwargs)


def file_fingerprint(path: str | None) -> str:
    if not path:
        return "none"
    try:
        with open(path, "rb") as fh:
            return digest("file", path, fh.read())
    except OSError:
        return "unreadable"