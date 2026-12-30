import pytest

from resolve_native.hosts import normalize_host, read_hosts


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        pytest.param("example.com", "example.com", id="normal-host"),
        pytest.param("EXAMPLE.COM", "example.com", id="uppercase-host"),
        pytest.param("www.example.com.", "www.example.com", id="trailing-dot"),
        pytest.param("example.com:8080", "example.com", id="host-with-port"),
        pytest.param(
            "_dmarc.example.com",
            "_dmarc.example.com",
            id="underscore-label",
        ),
        pytest.param(
            "http://example.com/path",
            "example.com",
            id="http-url",
        ),
        pytest.param(
            "https://example.com/path",
            "example.com",
            id="https-url",
        ),
        pytest.param(
            "ftp://example.com/path",
            "example.com",
            id="ftp-url",
        ),
        pytest.param(
            "api.example.com:8443",
            "api.example.com",
            id="host-with-custom-port",
        ),
        pytest.param(
            "api.example.com/path",
            "api.example.com",
            id="host-without-scheme-and-path",
        ),
        pytest.param(
            "   example.com   ",
            "example.com",
            id="surrounding-whitespace",
        ),
        pytest.param(
            "exämple.com",
            "xn--exmple-cua.com",
            id="international-domain",
        ),
        pytest.param(
            "a" * 63 + ".example.com",
            "a" * 63 + ".example.com",
            id="maximum-label-length",
        ),
    ],
)
def test_normalize_host_valid_input(raw: str, expected: str) -> None:
    assert normalize_host(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        pytest.param("# This is a comment", id="comment"),
        pytest.param("", id="empty-input"),
        pytest.param("   ", id="whitespace-only"),
        pytest.param("invalid host name", id="whitespace-inside-host"),
        pytest.param("*.example.com", id="wildcard-host"),
        pytest.param(
            "a" * 64 + ".example.com",
            id="label-exceeds-maximum-length",
        ),
        pytest.param(
            "bad_.-label.example.com",
            id="invalid-label-characters",
        ),
        pytest.param("a..b.example.com", id="consecutive-dots"),
    ],
)
def test_normalize_host_invalid_input(raw: str) -> None:
    assert normalize_host(raw) is None



def test_read_hosts_normalizes_deduplicates_and_preserves_order() -> None:
    hosts = [
        "B.example.com",
        "A.example.com",
        "b.example.com.",
        "A.example.com:8080",
    ]

    assert read_hosts(hosts) == [
        "b.example.com",
        "a.example.com",
    ]


def test_read_hosts_skips_invalid_hosts() -> None:
    hosts = [
        "example.com",
        "# This is a comment",
        "invalid host name",
        "*.example.com",
        "",
    ]

    assert read_hosts(hosts) == ["example.com"]


def test_read_hosts_empty_input() -> None:
    assert read_hosts([]) == []

def test_read_hosts_accepts_generator() -> None:
    hosts = (host for host in ["A.example.com", "a.example.com"])

    assert read_hosts(hosts) == ["a.example.com"]
