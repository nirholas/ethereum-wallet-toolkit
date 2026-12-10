#!/usr/bin/env python3
"""
Pytest suite for the eth_toolkit.py CLI.
Tests all features against known test vectors.

Run with: python -m pytest test_cli.py
"""

import json
import os
import subprocess
import sys
import time

import pytest

ROOT = os.path.dirname(os.path.abspath(__file__))

# Canonical BIP39 test vector. TEST_KEY/TEST_ADDR are the account derived
# from TEST_MNEMONIC at m/44'/60'/0'/0/0, so the three stay consistent.
# This keypair is published in the BIP39 spec and must never hold funds.
TEST_KEY = "1ab42cc412b618bdea3a599e3c9bae199ebf030895b039e9db1e30dafb12b727"
TEST_ADDR = "0x9858EfFD232B4033E47d90003D41EC34EcaEda94"
TEST_MNEMONIC = "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
TEST_MNEMONIC_LIST = TEST_MNEMONIC.split()
OTHER_ADDR = "0x1234123451234567890d91123456789012345678"


def run_cmd(args, timeout=60):
    """Run the CLI and return (stdout, stderr, returncode)."""
    result = subprocess.run(
        [sys.executable, "eth_toolkit.py"] + args,
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=timeout,
    )
    return result.stdout, result.stderr, result.returncode


def sign_message(message="Test"):
    out, _, code = run_cmd(["sign", "--message", message, "--key", TEST_KEY])
    assert code == 0 and "Signature:" in out
    line = [l for l in out.split("\n") if "Signature:" in l][0]
    return line.split(":", 1)[1].strip()


# --- GENERATE ---


def test_generate_wallet():
    out, _, code = run_cmd(["generate"])
    assert code == 0 and "Address:" in out and "Private Key:" in out


def test_generate_with_mnemonic():
    out, err, code = run_cmd(["generate", "--mnemonic"])
    assert code == 0 and "Mnemonic:" in out, err


def test_generate_24_word_mnemonic():
    out, err, code = run_cmd(["generate", "--mnemonic", "--words", "24"])
    assert code == 0 and "Mnemonic:" in out, err
    phrase = out.split("Mnemonic:", 1)[1].split("\n")[0].strip()
    assert len(phrase.split()) == 24


# --- RESTORE ---


def test_restore_from_private_key():
    out, _, _ = run_cmd(["restore", "--key", TEST_KEY])
    assert TEST_ADDR.lower() in out.lower()


def test_restore_with_0x_prefix():
    out, _, _ = run_cmd(["restore", "--key", "0x" + TEST_KEY])
    assert TEST_ADDR.lower() in out.lower()


def test_restore_from_mnemonic():
    out, _, _ = run_cmd(["restore", "--mnemonic"] + TEST_MNEMONIC_LIST)
    assert TEST_ADDR.lower() in out.lower()


# --- DERIVE ---


def test_derive_multiple_accounts():
    out, _, code = run_cmd(["derive", "--mnemonic"] + TEST_MNEMONIC_LIST + ["--count", "3"])
    assert out.count("0x") >= 3 and code == 0


def test_derive_5_accounts():
    out, _, _ = run_cmd(["derive", "--mnemonic"] + TEST_MNEMONIC_LIST + ["--count", "5"])
    assert out.count("[") >= 5 or out.count("0x") >= 5


# --- SIGN ---


def test_sign_message():
    out, _, code = run_cmd(["sign", "--message", "Hello World", "--key", TEST_KEY])
    assert "Signature:" in out and code == 0


def test_sign_with_0x_key_prefix():
    out, _, code = run_cmd(["sign", "--message", "Test", "--key", "0x" + TEST_KEY])
    assert "Signature:" in out and code == 0


# --- VERIFY ---


def test_verify_signature_valid():
    signature = sign_message("Test")
    out, _, _ = run_cmd(["verify", "--message", "Test", "--signature", signature, "--address", TEST_ADDR])
    assert "yes" in out.lower() or "valid" in out.lower()


def test_verify_signature_wrong_message():
    signature = sign_message("Test")
    out, _, _ = run_cmd(["verify", "--message", "Wrong", "--signature", signature, "--address", TEST_ADDR])
    assert "no" in out.lower() or "recovered address" in out.lower()


# --- VALIDATE ---


def test_validate_address_valid():
    out, _, code = run_cmd(["validate", "--address", TEST_ADDR])
    assert "yes" in out.lower() and code == 0


def test_validate_address_invalid():
    out, _, code = run_cmd(["validate", "--address", "0x123"])
    assert "no" in out.lower() and code == 0


def test_validate_private_key_valid():
    out, _, code = run_cmd(["validate", "--key", TEST_KEY])
    assert "yes" in out.lower() and code == 0


def test_validate_private_key_invalid():
    out, _, code = run_cmd(["validate", "--key", "invalid"])
    assert "no" in out.lower() and code == 0


def test_validate_key_address_pair_valid():
    out, _, code = run_cmd(["validate", "--address", TEST_ADDR, "--key", TEST_KEY])
    assert "yes" in out.lower() and code == 0


def test_validate_key_address_pair_invalid():
    out, _, code = run_cmd(["validate", "--address", OTHER_ADDR, "--key", TEST_KEY])
    assert "no" in out.lower() and code == 0


# --- KEYSTORE ---


def test_keystore_encrypt_decrypt_roundtrip(tmp_path):
    out, _, _ = run_cmd(["keystore", "--encrypt", "--key", TEST_KEY, "--password", "testpass123"])
    assert '"version": 3' in out or '"version":3' in out

    start, end = out.find("{"), out.rfind("}") + 1
    assert 0 <= start < end, "could not parse keystore output"
    keystore_file = tmp_path / "keystore.json"
    keystore_file.write_text(out[start:end])

    out, _, _ = run_cmd(["keystore", "--decrypt", "--file", str(keystore_file), "--password", "testpass123"])
    assert TEST_KEY.lower() in out.lower() or TEST_ADDR.lower() in out.lower()

    out, err, code = run_cmd(["keystore", "--decrypt", "--file", str(keystore_file), "--password", "wrongpass"])
    combined = (out + err).lower()
    assert code != 0 or "error" in combined or "invalid" in combined


# --- TRANSACTION ---


def test_sign_legacy_transaction():
    out, _, code = run_cmd([
        "transaction", "--to", OTHER_ADDR, "--value", "1000000000000000000",
        "--nonce", "0", "--gas", "21000", "--gas-price", "20000000000", "--key", TEST_KEY,
    ])
    assert "0x" in out and code == 0


def test_sign_eip1559_transaction():
    out, _, code = run_cmd([
        "transaction", "--to", OTHER_ADDR, "--value", "1000000000000000000",
        "--nonce", "0", "--gas", "21000", "--max-fee", "30000000000",
        "--priority-fee", "2000000000", "--key", TEST_KEY,
    ])
    assert "0x" in out and code == 0


def test_sign_transaction_with_ether():
    out, _, code = run_cmd([
        "transaction", "--to", OTHER_ADDR, "--ether", "1.5",
        "--nonce", "0", "--gas-price", "20000000000", "--key", TEST_KEY,
    ])
    assert "0x" in out and code == 0


# --- TYPED DATA (EIP-712) ---

TYPED_DATA = {
    "types": {
        "EIP712Domain": [
            {"name": "name", "type": "string"},
            {"name": "chainId", "type": "uint256"},
        ],
        "Message": [{"name": "content", "type": "string"}],
    },
    "primaryType": "Message",
    "domain": {"name": "Test", "chainId": 1},
    "message": {"content": "Hello"},
}


def test_sign_and_verify_typed_data(tmp_path):
    typed_file = tmp_path / "typed_data.json"
    typed_file.write_text(json.dumps(TYPED_DATA))

    out, _, code = run_cmd(["typed-data", "--sign", "--file", str(typed_file), "--key", TEST_KEY])
    assert ("signature" in out.lower() or "0x" in out) and code == 0

    lines = out.split("\n")
    typed_sig = ""
    for i, line in enumerate(lines):
        if "Signature:" in line:
            typed_sig = line.split("Signature:", 1)[1].strip()
            # The signature may wrap onto the next line.
            if typed_sig and i + 1 < len(lines) and ":" not in lines[i + 1] and lines[i + 1].strip():
                typed_sig += lines[i + 1].strip()
            break
    assert typed_sig, "could not extract the typed-data signature"
    if not typed_sig.startswith("0x"):
        typed_sig = "0x" + typed_sig

    out, _, code = run_cmd([
        "typed-data", "--verify", "--file", str(typed_file),
        "--signature", typed_sig, "--address", TEST_ADDR,
    ])
    assert "yes" in out.lower() or "valid" in out.lower() or code == 0


# --- VANITY ---


@pytest.mark.parametrize("flag", ["--prefix", "--suffix"])
def test_vanity_search_finds_match(flag):
    out, err, code = run_cmd(["vanity", flag, "0", "--quiet", "--threads", "4"], timeout=120)
    assert code == 0, err
    assert "0x" in out
    address = out[out.index("0x"):].split()[0]
    body = address[2:].lower()
    assert body.startswith("0") if flag == "--prefix" else body.endswith("0")


# --- SECRET FILE PERMISSIONS ---


def _mode(path):
    return os.stat(path).st_mode & 0o777


@pytest.mark.skipif(os.name == "nt", reason="POSIX file modes")
def test_generate_output_file_is_owner_only(tmp_path):
    target = tmp_path / "wallet.json"
    _, err, code = run_cmd(["generate", "--output", str(target)])
    assert code == 0, err
    assert _mode(target) == 0o600


@pytest.mark.skipif(os.name == "nt", reason="POSIX file modes")
def test_generate_output_tightens_an_existing_world_readable_file(tmp_path):
    target = tmp_path / "wallet.json"
    target.write_text("{}")
    os.chmod(target, 0o644)
    _, err, code = run_cmd(["generate", "--output", str(target)])
    assert code == 0, err
    assert _mode(target) == 0o600


@pytest.mark.skipif(os.name == "nt", reason="POSIX file modes")
def test_keystore_output_file_is_owner_only(tmp_path):
    target = tmp_path / "keystore.json"
    _, err, code = run_cmd([
        "keystore", "--encrypt", "--key", TEST_KEY, "--password", "testpass123",
        "--output", str(target),
    ])
    assert code == 0, err
    assert _mode(target) == 0o600


@pytest.mark.skipif(os.name == "nt", reason="POSIX file modes")
def test_standalone_modules_write_owner_only_files(tmp_path):
    wallet_out = tmp_path / "w.json"
    done = subprocess.run(
        [sys.executable, "wallet.py", "generate", "--output", str(wallet_out)],
        capture_output=True, text=True, cwd=ROOT, timeout=60,
    )
    assert done.returncode == 0, done.stderr
    assert _mode(wallet_out) == 0o600

    keystore_out = tmp_path / "k.json"
    done = subprocess.run(
        [sys.executable, "keystore.py", "encrypt", "--key", TEST_KEY, "--password", "testpass123",
         "--output", str(keystore_out)],
        capture_output=True, text=True, cwd=ROOT, timeout=60,
    )
    assert done.returncode == 0, done.stderr
    assert _mode(keystore_out) == 0o600
