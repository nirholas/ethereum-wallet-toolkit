#!/usr/bin/env python3
"""
Comprehensive verification script for all 5 MCP servers.
Tests with REAL Ethereum data to prove implementations work.
"""

import sys
import os

# Add all server source paths, relative to this script so it runs from any checkout
REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
for _server in (
    'signing-mcp-server',
    'transaction-mcp-server',
    'validation-mcp-server',
    'keystore-mcp-server',
    'ethereum-wallet-mcp',
):
    sys.path.insert(0, os.path.join(REPO_ROOT, _server, 'src'))

print("=" * 70)
print("ETHEREUM WALLET TOOLKIT - COMPREHENSIVE VERIFICATION")
print("=" * 70)

# Test data - REAL Ethereum keys and addresses (FOR TESTING ONLY)
TEST_PRIVATE_KEY = '0x4c0883a69102937d6231471b5dbb6204fe5129617082792ae468d01a3f362318'
TEST_ADDRESS = '0x2c7536E3605D9C16a7a3D7b1898e529396a65c23'
VITALIK_ADDRESS = '0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045'

passed_tests = 0
failed_tests = 0

def test(name, condition, details=""):
    global passed_tests, failed_tests
    if condition:
        print(f"  ✅ {name}")
        passed_tests += 1
    else:
        print(f"  ❌ {name}")
        if details:
            print(f"      Details: {details}")
        failed_tests += 1

server_errors = []


def server_failed(name, exc):
    """A server whose section crashes counts as a failure, never a silent pass."""
    server_errors.append(name)
    print(f"\n❌ {name} Error: {exc}")
    import traceback
    traceback.print_exc()


# ============================================================================
# SERVER 1: Validation MCP Server
# ============================================================================
print("\n" + "=" * 70)
print("SERVER 1: VALIDATION MCP SERVER")
print("=" * 70)

try:
    from validation_mcp.tools.address_validation import validate_address_impl
    from validation_mcp.tools.checksum import to_checksum_impl, is_checksum_address_impl
    from validation_mcp.tools.hex_validation import validate_hex_impl
    from validation_mcp.tools.key_validation import validate_private_key_impl
    from validation_mcp.tools.hashing import compute_keccak256_impl
    from validation_mcp.tools.derivation import derive_address_from_private_key_impl
    from validation_mcp.tools.selectors import encode_function_selector_impl
    from validation_mcp.tools.storage import calculate_storage_slot_impl

    print("\n📋 Address Validation Tests:")

    result = validate_address_impl(TEST_ADDRESS)
    test("Valid checksummed address", result.get('is_valid') is True)

    result = validate_address_impl(TEST_ADDRESS.lower())
    test("Lowercase address valid", result.get('is_valid') is True)

    result = validate_address_impl('0xinvalid')
    test("Invalid address rejected", result.get('is_valid') is False)

    print("\n📋 Checksum Tests:")

    result = to_checksum_impl(TEST_ADDRESS.lower())
    test("To checksum conversion", result.get('checksum_address') == TEST_ADDRESS,
         f"Got: {result.get('checksum_address')}")

    result = is_checksum_address_impl(TEST_ADDRESS)
    test("Checksummed address recognised", result.get('was_already_checksummed') is True)

    result = is_checksum_address_impl(TEST_ADDRESS.lower())
    test("Lowercase address is not checksummed", result.get('was_already_checksummed') is False)

    print("\n📋 Hex Validation Tests:")

    result = validate_hex_impl('0x1234abcd')
    test("Valid hex validation", result.get('is_valid') is True)

    result = validate_hex_impl('0xGGGG')
    test("Invalid hex rejected", result.get('is_valid') is False)

    print("\n📋 Key Validation Tests:")

    result = validate_private_key_impl(TEST_PRIVATE_KEY)
    test("Valid private key", result.get('is_valid') is True)
    test("Private key derives the expected address",
         result.get('derived_address') == TEST_ADDRESS,
         f"Got: {result.get('derived_address')}")

    result = validate_private_key_impl('0x1234')  # Too short
    test("Short private key rejected", result.get('is_valid') is False)

    print("\n📋 Keccak256 Hashing Tests:")

    # keccak256("hello")
    result = compute_keccak256_impl('hello', input_type='text')
    expected = '0x1c8aff950685c2ed4bc3174f3472287b56d9517b9c948127319a09a7a36deac8'
    test("Keccak256 'hello'", result.get('hash', '').lower() == expected,
         f"Got: {result}")

    print("\n📋 Address Derivation Tests:")

    result = derive_address_from_private_key_impl(TEST_PRIVATE_KEY)
    test("Derive address from private key",
         result.get('address', '').lower() == TEST_ADDRESS.lower(),
         f"Got: {result.get('address')}")

    print("\n📋 Function Selector Tests:")

    # transfer(address,uint256) = 0xa9059cbb
    result = encode_function_selector_impl('transfer(address,uint256)')
    test("Function selector 'transfer'",
         result.get('selector', '').lower() == '0xa9059cbb',
         f"Got: {result.get('selector')}")

    # An event topic is the full keccak256 of the event signature
    result = encode_function_selector_impl('Transfer(address,address,uint256)')
    expected_topic = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
    test("Event topic 'Transfer'",
         result.get('full_hash', '').lower() == expected_topic,
         f"Got: {result.get('full_hash')}")

    print("\n📋 Storage Slot Tests:")

    result = calculate_storage_slot_impl('0')
    test("Simple storage slot 0",
         result.get('storage_slot') == '0x' + '0' * 64,
         f"Got: {result.get('storage_slot')}")

    print("\n✅ Validation MCP Server: section complete")

except Exception as e:
    server_failed("Validation MCP Server", e)

# ============================================================================
# SERVER 2: Signing MCP Server
# ============================================================================
print("\n" + "=" * 70)
print("SERVER 2: SIGNING MCP SERVER")
print("=" * 70)

try:
    from signing_mcp.tools.message_signing import sign_message_impl, verify_message_impl
    from signing_mcp.tools.hash_signing import (
        sign_hash_impl,
        verify_hash_signature_impl,
        RISK_ACKNOWLEDGEMENT
    )
    from signing_mcp.tools.signature_utils import decompose_signature_impl

    print("\n📋 Message Signing Tests:")

    result = sign_message_impl(message="Hello Ethereum!", private_key=TEST_PRIVATE_KEY)
    test("Sign message", 'signature' in result and not result.get('error'),
         f"Result: {result}")
    test("Signer is the key's address", result.get('signer') == TEST_ADDRESS,
         f"Got: {result.get('signer')}")

    if 'signature' in result:
        signature = result['signature']

        verify_result = verify_message_impl(
            message="Hello Ethereum!",
            signature=signature,
            expected_address=TEST_ADDRESS
        )
        test("Verify signature (correct signer)",
             verify_result.get('is_valid') is True,
             f"Result: {verify_result}")

        verify_result = verify_message_impl(
            message="Hello Ethereum!",
            signature=signature,
            expected_address=VITALIK_ADDRESS
        )
        test("Verify signature (wrong signer)",
             verify_result.get('is_valid') is False,
             f"Result: {verify_result}")

    print("\n📋 Hash Signing Tests (with risk acknowledgement):")

    test_hash = '0x' + 'a' * 64
    result = sign_hash_impl(
        message_hash=test_hash,
        private_key=TEST_PRIVATE_KEY,
        risk_acknowledgement=""
    )
    test("Sign hash without acknowledgement fails", result.get('error') is True)

    result = sign_hash_impl(
        message_hash=test_hash,
        private_key=TEST_PRIVATE_KEY,
        risk_acknowledgement=RISK_ACKNOWLEDGEMENT
    )
    test("Sign hash with acknowledgement",
         'signature' in result and not result.get('error'),
         f"Result: {result}")

    if 'signature' in result and not result.get('error'):
        verify_result = verify_hash_signature_impl(
            message_hash=test_hash,
            signature=result['signature'],
            expected_signer=TEST_ADDRESS
        )
        test("Verify hash signature",
             verify_result.get('is_valid') is True,
             f"Result: {verify_result}")

    print("\n📋 Signature Decomposition Tests:")

    test_sig = '0x' + 'ab' * 32 + 'cd' * 32 + '1b'  # v=27
    result = decompose_signature_impl(test_sig)
    test("Decompose signature components",
         result.get('v') == 27 and result.get('r') == '0x' + 'ab' * 32
         and result.get('s') == '0x' + 'cd' * 32,
         f"Result: {result}")

    print("\n✅ Signing MCP Server: section complete")

except Exception as e:
    server_failed("Signing MCP Server", e)

# ============================================================================
# SERVER 3: Keystore MCP Server
# ============================================================================
print("\n" + "=" * 70)
print("SERVER 3: KEYSTORE MCP SERVER")
print("=" * 70)

try:
    from keystore_mcp.tools.encrypt import encrypt_keystore_impl
    from keystore_mcp.tools.decrypt import decrypt_keystore_impl
    from keystore_mcp.tools.validation import validate_keystore_impl

    print("\n📋 Keystore Encryption Tests:")

    result = encrypt_keystore_impl(private_key=TEST_PRIVATE_KEY, password="test123password")
    test("Encrypt private key to keystore",
         'keystore' in result and not result.get('error'),
         f"Keys: {list(result.keys()) if isinstance(result, dict) else result}")

    if 'keystore' in result:
        keystore = result['keystore']

        print("\n📋 Keystore Validation Tests:")

        validate_result = validate_keystore_impl(keystore)
        test("Validate keystore format",
             validate_result.get('is_valid') is True,
             f"Result: {validate_result}")

        print("\n📋 Keystore Decryption Tests:")

        decrypt_result = decrypt_keystore_impl(keystore=keystore, password="test123password")
        test("Decrypt keystore (correct password)",
             'private_key' in decrypt_result and not decrypt_result.get('error'),
             f"Keys: {list(decrypt_result.keys()) if isinstance(decrypt_result, dict) else decrypt_result}")

        if 'private_key' in decrypt_result:
            decrypted_key = decrypt_result['private_key'].lower()
            test("Decrypted key matches original",
                 decrypted_key == TEST_PRIVATE_KEY.lower(),
                 f"Decrypted: {decrypted_key[:20]}...")

        decrypt_result = decrypt_keystore_impl(keystore=keystore, password="wrongpassword")
        test("Decrypt keystore (wrong password fails)",
             decrypt_result.get('error') is True and 'private_key' not in decrypt_result,
             f"Result: {decrypt_result}")

    print("\n✅ Keystore MCP Server: section complete")

except Exception as e:
    server_failed("Keystore MCP Server", e)

# ============================================================================
# SERVER 4: Transaction MCP Server
# ============================================================================
print("\n" + "=" * 70)
print("SERVER 4: TRANSACTION MCP SERVER")
print("=" * 70)

try:
    from transaction_mcp.tools.building import (
        build_legacy_transaction_impl,
        build_eip1559_transaction_impl
    )
    from transaction_mcp.tools.signing import sign_transaction_impl
    from transaction_mcp.tools.decoding import decode_raw_transaction_impl
    from transaction_mcp.tools.gas import get_gas_estimate_impl

    print("\n📋 Transaction Building Tests:")

    result = build_legacy_transaction_impl(
        to=VITALIK_ADDRESS,
        value_wei=10**18,  # 1 ETH
        nonce=0,
        gas_price_gwei=20,
        gas_limit=21000,
        chain_id=1
    )
    test("Build legacy transaction",
         result.get('transaction', {}).get('gasPrice') == 20 * 10**9 and not result.get('error'),
         f"Result: {result}")

    result = build_eip1559_transaction_impl(
        to=VITALIK_ADDRESS,
        value_wei=10**18,
        nonce=0,
        max_fee_per_gas_gwei=30,
        max_priority_fee_gwei=2,
        gas_limit=21000,
        chain_id=1
    )
    test("Build EIP-1559 transaction",
         result.get('transaction', {}).get('maxFeePerGas') == 30 * 10**9 and not result.get('error'),
         f"Result: {result}")

    print("\n📋 Transaction Signing Tests:")

    result = sign_transaction_impl(
        to=VITALIK_ADDRESS,
        value=10**18,
        nonce=0,
        gas=21000,
        chain_id=1,
        private_key=TEST_PRIVATE_KEY,
        gas_price=20 * 10**9
    )
    test("Sign transaction",
         'raw_transaction' in result and not result.get('error'),
         f"Result: {result}")
    test("Signed by the key's address", result.get('from') == TEST_ADDRESS,
         f"Got: {result.get('from')}")

    raw_tx = result.get('raw_transaction')

    if raw_tx:
        print("\n📋 Transaction Decoding Tests:")

        decode_result = decode_raw_transaction_impl(raw_tx)
        test("Decode raw transaction round-trips",
             decode_result.get('to') == VITALIK_ADDRESS
             and decode_result.get('value_wei') == 10**18
             and decode_result.get('chain_id') == 1,
             f"Result: {decode_result}")

    print("\n📋 Gas Estimation Tests:")

    result = get_gas_estimate_impl("transfer")
    test("Estimate gas for transfer", result.get('estimated_gas') == 21000,
         f"Result: {result}")

    print("\n✅ Transaction MCP Server: section complete")

except Exception as e:
    server_failed("Transaction MCP Server", e)

# ============================================================================
# SERVER 5: Ethereum Wallet MCP Server
# ============================================================================
print("\n" + "=" * 70)
print("SERVER 5: ETHEREUM WALLET MCP SERVER")
print("=" * 70)

try:
    import asyncio
    from ethereum_wallet_mcp.tools.wallet_generation import register_wallet_tools

    class _ToolCollector:
        """Stands in for the MCP server: records each tool register_wallet_tools defines."""

        def __init__(self):
            self.tools = {}

        def tool(self, *args, **kwargs):
            def decorator(fn):
                self.tools[fn.__name__] = fn
                return fn
            return decorator

    collector = _ToolCollector()
    register_wallet_tools(collector)
    tools = collector.tools

    print("\n📋 Wallet Generation Tests:")

    result = asyncio.run(tools['generate_wallet']())
    test("Generate new wallet",
         'address' in result and 'private_key' in result,
         f"Keys: {list(result.keys()) if isinstance(result, dict) else result}")

    if 'address' in result and 'private_key' in result:
        from validation_mcp.tools.derivation import derive_address_from_private_key_impl
        derived = derive_address_from_private_key_impl(result['private_key'])
        test("Generated address matches private key",
             derived.get('address', '').lower() == result['address'].lower(),
             f"Generated: {result['address']}, Derived: {derived.get('address')}")

    result = asyncio.run(tools['generate_wallet_with_mnemonic']())
    test("Generate wallet with mnemonic",
         len(str(result.get('mnemonic', '')).split()) == 12,
         f"Keys: {list(result.keys()) if isinstance(result, dict) else result}")

    # BIP-39 reference mnemonic, m/44'/60'/0'/0/0
    result = asyncio.run(tools['restore_wallet_from_mnemonic'](
        "abandon abandon abandon abandon abandon abandon "
        "abandon abandon abandon abandon abandon about"
    ))
    test("Restore wallet from reference mnemonic",
         result.get('address') == '0x9858EfFD232B4033E47d90003D41EC34EcaEda94',
         f"Got: {result.get('address')}")

    print("\n✅ Ethereum Wallet MCP Server: section complete")

except Exception as e:
    server_failed("Ethereum Wallet MCP Server", e)

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print("FINAL SUMMARY")
print("=" * 70)
print(f"\n✅ Passed: {passed_tests}")
print(f"❌ Failed: {failed_tests}")
print(f"📊 Total:  {passed_tests + failed_tests}")
if server_errors:
    print(f"💥 Crashed: {', '.join(server_errors)}")

if failed_tests == 0 and not server_errors and passed_tests > 0:
    print("\n🎉 ALL TESTS PASSED! All 5 MCP servers are working correctly!")
    sys.exit(0)
else:
    print("\n⚠️  Verification failed. Please review the output above.")
    sys.exit(1)
