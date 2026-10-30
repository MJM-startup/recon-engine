from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit
import tldextract


_LABEL = r"(?!-)[a-z0-9-]{1,63}(?<!-)"
_HOSTNAME_RE = re.compile(rf"^(?:{_LABEL}\.)+{_LABEL}$")


def normalize_host(value: str) -> str:
    host = value.strip().rstrip(".").lower()

    if not host:
        raise ValueError("empty host")

    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        pass

    return host

def is_valid_domain(value: str) -> bool:

    try:
        host = normalize_host(value)
    except ValueError:
        return False
    
    if is_ip_address(host):
        return False
    
    return bool(_HOSTNAME_RE.match(host))

def is_ip_address(value: str) -> bool:

    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False

def is_in_scope(host: str, root: str) -> bool:

    host = host.strip().lower().rstrip(".")
    root = root.strip().lower().rstrip(".")
    return bool(root) and (host == root or host.endswith("." + root))

_TLD_EXTRACTOR = tldextract.TLDExtract(
    suffix_list_urls=(),
    include_psl_private_domains=True,
)

def registrable_root(host: str) -> str:

    host = normalize_host(host)
    if is_ip_address(host):
        return host
    
    result = _TLD_EXTRACTOR(host)
    root = result.top_domain_under_public_suffix

    return root or host

def host_from_url(url: str) -> str:

    candidate = url if ("://" in url or url.startswith("//")) else f"//{url}"
    parts = urlsplit(candidate, scheme="")
    if not parts.hostname:
        raise ValueError(f"cannot extract host from URL: {url!r}")
    return normalize_host(parts.hostname)

def normalize_target(value: str) -> str:

    raw = value.strip()
    if not raw:
        raise ValueError("empty target")

    looks_like_url = "://" in raw or "/" in raw or "@" in raw or raw.count(":") == 1
    host = host_from_url(raw) if looks_like_url else normalize_host(raw)
    if not is_valid_domain(host) and not is_ip_address(host):
        raise ValueError(f"target is neither a valid domain nor IP: {value!r}")
    return host