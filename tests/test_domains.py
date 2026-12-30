import pytest

from recon.utils.domains import (
    host_from_url,
    is_in_scope,
    is_ip_address,
    is_valid_domain,
    normalize_host,
    normalize_target,
    registrable_root,
)


def test_normalize_host_lowercases():
    assert normalize_host("EXAMPLE.COM") == "example.com"

def test_normalize_host_removes_trailing_dot():
    assert normalize_host("example.com.") == "example.com"

def test_normalize_host_strips_whitespace():
    assert normalize_host("  example.com  ") == "example.com"

def test_normalize_host_preserves_punycode():
    assert normalize_host("xn--exmple-cua.com") == "xn--exmple-cua.com"

def test_normalize_host_converts_idn_to_punycode():
    assert normalize_host("exämple.com") == "xn--exmple-cua.com"

def test_normalize_host_multiple_trailing_dots():
    assert normalize_host("example.com..") == "example.com"

def test_normalize_host_rejects_empty_value():
    with pytest.raises(ValueError, match="empty host"):
        normalize_host("   ")

def test_normalize_host_invalid_idna_falls_back():

    invalid_host = "not_a_valid_host_.com"
    result = normalize_host(invalid_host)

    assert isinstance(result, str)



def test_is_valid_domain():

    assert is_valid_domain("example.com") is True
    assert is_valid_domain("example.com.") is True
    assert is_valid_domain("example..") is False
    assert is_valid_domain("example") is False
    assert is_valid_domain("example.com/") is False
    assert is_valid_domain("example.com:80") is False
    assert is_valid_domain("...") is False
    assert is_valid_domain("exämple.com") is True

def test_is_valid_domain_rejects_ips():

    assert is_valid_domain("192.168.1.1") is False
    assert is_valid_domain("127.0.0.1") is False



def test_is_ip_address():

    assert is_ip_address("192.168.1.1") is True
    assert is_ip_address("127.0.0.1") is True

def test_is_ip_address_rejects_invalid_ips():

    assert is_ip_address("999.999.999.999") is False
    assert is_ip_address("example.com") is False
    assert is_ip_address("not_an_ip") is False
    assert is_ip_address("...") is False
    assert is_ip_address(" ") is False



def test_is_in_scope():

    assert is_in_scope("sub.example.com", "example.com") is True
    assert is_in_scope("example.com", "example.com") is True
    assert is_in_scope("example.com.", "example.com") is True
    assert is_in_scope("sub.example.com.", "example.com") is True
    assert is_in_scope("example.org", "example.com") is False
    assert is_in_scope("sub.example.org", "example.com") is False
    assert is_in_scope("example.com", "") is False
    assert is_in_scope(" ", " ") is False
    assert is_in_scope("admin.exämple.com", "exämple.com") is True



def test_registrable_root_standard_domain():
    assert registrable_root("example.com") == "example.com"

def test_registrable_root_subdomain():
    assert registrable_root("sub.example.com") == "example.com"

def test_registrable_root_deep_subdomain():
    assert registrable_root("a.b.c.example.co.uk") == "example.co.uk"

def test_registrable_root_ip_address():
    assert registrable_root("192.168.1.1") == "192.168.1.1"

def test_registrable_root_case_insensitivity():
    assert registrable_root("SUB.Exämple.Co.Uk") == "xn--exmple-cua.co.uk"

def test_registrable_root_whitespace_and_dots():
    assert registrable_root("  sub.example.com.  ") == "example.com"


def test_host_from_url_full_url():
    assert host_from_url("https://example.com/path?query=1") == "example.com"

def test_host_from_url_with_port():
    assert host_from_url("http://example.com:8080/path") == "example.com"

def test_host_from_url_without_scheme():
    assert host_from_url("example.com/path") == "example.com"

def test_host_from_url_double_slash():
    assert host_from_url("//sub.example.com/path") == "sub.example.com"

def test_host_from_url_idn():
    assert host_from_url("https://exämple.com") == "xn--exmple-cua.com"

def test_host_from_url_invalid():
    with pytest.raises(ValueError):
        host_from_url("   ")

def test_host_from_url_ipv4():
    assert host_from_url("http://192.168.1.1/path") == "192.168.1.1"

def test_host_from_url_ipv4_with_port():
    assert host_from_url("https://10.0.0.1:8443") == "10.0.0.1"

def test_host_from_url_ipv6():
    assert host_from_url("http://[2001:db8::1]/path") == "2001:db8::1"



def test_normalize_target_plain_domain():
    assert normalize_target("EXAMPLE.COM") == "example.com"

def test_normalize_target_url():
    assert normalize_target("https://sub.example.com/path?query=test") == "sub.example.com"

def test_normalize_target_host_with_port():
    assert normalize_target("example.com:8080") == "example.com"

def test_normalize_target_ipv4():
    assert normalize_target("192.168.1.1") == "192.168.1.1"

def test_normalize_target_ipv4_with_port():
    assert normalize_target("10.0.0.1:443") == "10.0.0.1"

def test_normalize_target_empty():
    with pytest.raises(ValueError):
        normalize_target("   ")

def test_normalize_target_invalid():
    with pytest.raises(ValueError):
        normalize_target("invalid..target..com")
