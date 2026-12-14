"""
Keystores that are valid JSON but not a JSON object (a list, a string, a
number) must come back as a structured INVALID_KEYSTORE error, never an
AttributeError from calling .get() on a list.
"""

import json

import pytest

from keystore_mcp.tools.decrypt import change_keystore_password_impl, decrypt_keystore_impl
from keystore_mcp.tools.encrypt import encrypt_keystore_impl
from keystore_mcp.tools.validation import get_keystore_info_impl, validate_keystore_impl
from keystore_mcp.utils.file_utils import list_keystore_files

NON_OBJECTS = ["[]", "[1, 2]", '"crypto"', "42", "null"]
TEST_KEY = "0x4c0883a69102937d6231471b5dbb6204fe5129617082792ae468d01a3f362318"


@pytest.mark.parametrize("raw", NON_OBJECTS)
def test_decrypt_rejects_non_object(raw):
    result = decrypt_keystore_impl(raw, "password")
    assert result["error"] is True
    assert result["code"] == "INVALID_KEYSTORE"


@pytest.mark.parametrize("raw", NON_OBJECTS)
def test_change_password_rejects_non_object(raw):
    result = change_keystore_password_impl(raw, "old", "new")
    assert result["error"] is True
    assert result["code"] == "INVALID_KEYSTORE"


@pytest.mark.parametrize("raw", NON_OBJECTS)
def test_validate_rejects_non_object(raw):
    result = validate_keystore_impl(raw)
    assert result["error"] is True
    assert result["code"] == "INVALID_KEYSTORE"


@pytest.mark.parametrize("raw", NON_OBJECTS)
def test_info_rejects_non_object(raw):
    result = get_keystore_info_impl(raw)
    assert result["error"] is True
    assert result["code"] == "INVALID_KEYSTORE"


def test_list_keystore_files_skips_non_object_json(tmp_path):
    keystore = encrypt_keystore_impl(TEST_KEY, "password", kdf="pbkdf2")["keystore"]
    (tmp_path / "real.json").write_text(json.dumps(keystore))
    (tmp_path / "list.json").write_text('["Crypto"]')
    (tmp_path / "null.json").write_text("null")

    found = list_keystore_files(tmp_path)

    assert [k["filename"] for k in found] == ["real.json"]
    assert found[0]["kdf"] == "pbkdf2"
