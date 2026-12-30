from recon.utils.hashing import  digest, cache_key,file_fingerprint
from unittest.mock import patch


def test_digest():
    first = digest("cache", "dns", 10)
    second = digest("cache", "dns", 10)

    assert first == second

def test_digest_ignores_dict_key_order():
    first = digest({"name": "Ali", "age": 20})
    second = digest({"age": 20, "name": "Ali"})

    assert first == second

def test_cache_key():
    first = cache_key("cache", "dns", 10)
    second = cache_key("cache", "dns", 10)

    assert first == second

def test_digest_preserves_argument_order():
    first = digest("cache", "dns", 10)
    second = digest("cache", 10, "dns")

    assert first != second

def test_cache_key_changes_value():
    first = cache_key("cache", "dns", 10)
    second = cache_key("cache", "dns", 20)

    assert first != second

def test_file_fingerprint_with_none_path():
    fingerprint = file_fingerprint(None)

    assert fingerprint == "none"

def test_file_fingerprint_changes_when_content_changes(tmp_path):
    file_path = tmp_path / "wordlist.txt"

    file_path.write_bytes(b"admin\nlogin\n")
    first = file_fingerprint(str(file_path))

    file_path.write_bytes(b"admin\nlogin\ndashboard\n")
    second = file_fingerprint(str(file_path))

    assert first != second

def test_file_fingerprint_changes_when_path_changes(tmp_path):
    first_file_path = tmp_path / "wordlist1.txt"
    second_file_path = tmp_path / "wordlist2.txt"

    first_file_path.write_bytes(b"admin\nlogin\n")
    second_file_path.write_bytes(b"admin\nlogin\n")

    first = file_fingerprint(str(first_file_path))
    second = file_fingerprint(str(second_file_path))

    assert first != second

def test_file_fingerprint_with_unreadable_file():
    with patch("builtins.open", side_effect=PermissionError):
        fingerprint = file_fingerprint("unreadable.txt")

    assert fingerprint == "unreadable"

def test_file_fingerprint_missing_file_returns_unreadable(tmp_path):
    file_path = tmp_path / "missing.txt"

    assert file_fingerprint(str(file_path)) == "unreadable"

def test_file_fingerprint_is_stable(tmp_path):
    file_path = tmp_path / "wordlist.txt"
    file_path.write_bytes(b"admin\nlogin\n")

    first = file_fingerprint(str(file_path))
    second = file_fingerprint(str(file_path))

    assert first == second
