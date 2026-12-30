import re
from collections.abc import Iterable
from urllib.parse import urlsplit

_LABEL = re.compile(r"^[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?$")

def normalize_host(value: str) -> str | None:
    text = value.strip()

    if not text or text.startswith("#"):
        return None

    if "://" in text:
        text = urlsplit(text).hostname or ""
    elif "/" in text:
        text = text.split("/", 1)[0]

    if text.count(":") == 1:
        text = text.split(":", 1)[0]

    text = text.lower().rstrip(".")
    if not text or "*" in text or " " in text:
        return None

    try:
        text = text.encode("idna").decode("ascii")
    except UnicodeError:
        return None

    if len(text) > 253 or not all(_LABEL.match(label) for label in text.split(".")):
        return None

    return text


def read_hosts(lines: Iterable[str]) -> list[str]:

    hosts = (normalize_host(line) for line in lines)
    return list(dict.fromkeys(h for h in hosts if h))
