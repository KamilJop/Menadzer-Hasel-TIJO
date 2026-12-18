"""Unit tests for cryptographic services (Argon2id KDF, AES-256-GCM, and payloads)."""

from __future__ import annotations

import base64
import secrets
from collections.abc import Callable

import pytest

from core.argon2_config import Argon2Config
from core.crypto import CryptoEngine
from core.crypto_constants import (
    AES_256_KEY_SIZE_BYTES,
    AES_GCM_NONCE_SIZE_BYTES,
    AES_GCM_TAG_SIZE_BYTES,
    DEFAULT_SALT_SIZE_BYTES,
)
from core.data_encryptor import DataEncryptor
from core.encrypted_payload import EncryptedPayload
from core.exceptions import (
    CryptoError,
    DecryptionError,
    InvalidKeyError,
    InvalidPasswordError,
)
from core.key_derivator import KeyDerivator


@pytest.mark.parametrize(
    ("password", "salt"),
    [
        pytest.param(
            "Master#VaultPassword2026!",
            b"0123456789abcdef",
            id="ascii_string_password",
        ),
        pytest.param(
            "ZażółćGęśląJaźń#🔒99",
            b"fedcba9876543210",
            id="unicode_polish_password",
        ),
        pytest.param(
            b"RawBinarySecretKeyMaterial#42",
            b"abcdefghijklmnop",
            id="raw_bytes_password",
        ),
        pytest.param(
            "ExtendedSaltPassword!1",
            b"s" * 32,
            id="extended_32_byte_salt",
        ),
    ],
)
def test_derive_key_is_deterministic_for_identical_password_and_salt(
    fast_argon2_config: Argon2Config,
    password: str | bytes,
    salt: bytes,
) -> None:
    """Verifies that Argon2id key derivation is deterministic and yields 32-byte keys.

    Args:
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        password: Input master password as string or bytes.
        salt: Cryptographic salt bytes.
    """
    # Arrange
    derivator = KeyDerivator()

    # Act
    first_key = derivator.derive_key(password=password, salt=salt, config=fast_argon2_config)
    second_key = derivator.derive_key(password=password, salt=salt, config=fast_argon2_config)

    # Assert
    assert isinstance(first_key, bytes)
    assert len(first_key) == AES_256_KEY_SIZE_BYTES
    assert first_key == second_key


@pytest.mark.parametrize(
    ("modified_password", "modified_salt"),
    [
        pytest.param(
            "Master#VaultPassword2026!",
            b"fedcba9876543210",
            id="different_salt_same_password",
        ),
        pytest.param(
            "Master#VaultPassword2026!",
            b"0123456789abcdee",
            id="single_byte_changed_in_salt",
        ),
        pytest.param(
            "Master#VaultPassword2026?",
            b"0123456789abcdef",
            id="single_char_typo_in_password",
        ),
        pytest.param(
            "master#VaultPassword2026!",
            b"0123456789abcdef",
            id="different_letter_case_in_password",
        ),
    ],
)
def test_derive_key_produces_different_keys_for_distinct_salts_or_passwords(
    fast_argon2_config: Argon2Config,
    modified_password: str,
    modified_salt: bytes,
) -> None:
    """Verifies that changing either password or salt yields an entirely distinct key.

    Args:
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        modified_password: Password variant to compare against the baseline.
        modified_salt: Salt variant to compare against the baseline.
    """
    # Arrange
    derivator = KeyDerivator()
    base_password = "Master#VaultPassword2026!"
    base_salt = b"0123456789abcdef"

    # Act
    base_key = derivator.derive_key(
        password=base_password,
        salt=base_salt,
        config=fast_argon2_config,
    )
    variant_key = derivator.derive_key(
        password=modified_password,
        salt=modified_salt,
        config=fast_argon2_config,
    )

    # Assert
    assert base_key != variant_key


@pytest.mark.parametrize(
    "invalid_password",
    [
        pytest.param("", id="empty_string"),
        pytest.param(b"", id="empty_bytes"),
        pytest.param(None, id="none_value"),
        pytest.param(123456, id="integer_value"),
        pytest.param(["Secret"], id="list_value"),
    ],
)
def test_derive_key_with_invalid_password_raises_invalid_password_error(
    fast_argon2_config: Argon2Config,
    invalid_password: object,
) -> None:
    """Verifies that empty or non-string/bytes passwords raise InvalidPasswordError.

    Args:
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        invalid_password: Invalid password input under test.
    """
    # Arrange
    derivator = KeyDerivator()
    valid_salt = b"0123456789abcdef"

    # Act & Assert
    with pytest.raises(InvalidPasswordError):
        derivator.derive_key(
            password=invalid_password,  # type: ignore[arg-type]
            salt=valid_salt,
            config=fast_argon2_config,
        )


@pytest.mark.parametrize(
    ("generator_method", "expected_length"),
    [
        pytest.param(
            CryptoEngine.generate_salt,
            DEFAULT_SALT_SIZE_BYTES,
            id="default_16_byte_salt",
        ),
        pytest.param(
            lambda: CryptoEngine.generate_salt(32),
            32,
            id="extended_32_byte_salt",
        ),
        pytest.param(
            CryptoEngine.generate_nonce,
            AES_GCM_NONCE_SIZE_BYTES,
            id="aes_gcm_12_byte_nonce",
        ),
    ],
)
def test_generate_salt_and_nonce_produce_unique_random_bytes(
    generator_method: Callable[[], bytes],
    expected_length: int,
) -> None:
    """Verifies that generated salts and nonces have exact lengths and do not repeat.

    Args:
        generator_method: Callable producing random cryptographic bytes.
        expected_length: Expected byte length of each generated token.
    """
    # Arrange
    sample_size = 1_000

    # Act
    generated_tokens = [generator_method() for _ in range(sample_size)]

    # Assert
    assert all(len(token) == expected_length for token in generated_tokens)
    assert len(set(generated_tokens)) == sample_size


@pytest.mark.parametrize(
    ("plaintext", "associated_data"),
    [
        pytest.param(b"", None, id="empty_payload"),
        pytest.param(
            "Zażółć gęślą jaźń — hasło🔒!".encode("utf-8"),
            None,
            id="utf8_polish_characters",
        ),
        pytest.param(
            b'{"title": "Bank", "username": "jan.kowalski", "password": "Secret#123"}',
            b"vault-v1",
            id="json_payload_with_aad",
        ),
        pytest.param(
            b"VaultEntryPayload#" * 910,
            b"vault-header-aad",
            id="large_16kb_vault_payload",
        ),
    ],
)
def test_aes_gcm_encrypt_decrypt_roundtrip_handles_various_payloads(
    plaintext: bytes,
    associated_data: bytes | None,
) -> None:
    """Verifies lossless AES-256-GCM encryption/decryption roundtrip and GCM tag sizing.

    Args:
        plaintext: Raw binary payload to encrypt and decrypt.
        associated_data: Optional authenticated unencrypted header data (AAD).
    """
    # Arrange
    encryptor = DataEncryptor()
    key = secrets.token_bytes(AES_256_KEY_SIZE_BYTES)

    # Act
    ciphertext, nonce = encryptor.encrypt(
        data=plaintext,
        key=key,
        associated_data=associated_data,
    )
    decrypted = encryptor.decrypt(
        ciphertext=ciphertext,
        key=key,
        nonce=nonce,
        associated_data=associated_data,
    )

    # Assert
    assert len(nonce) == AES_GCM_NONCE_SIZE_BYTES
    assert len(ciphertext) == len(plaintext) + AES_GCM_TAG_SIZE_BYTES
    if plaintext:
        assert plaintext not in ciphertext
    assert decrypted == plaintext


@pytest.mark.parametrize(
    "tamper_index_resolver",
    [
        pytest.param(lambda _ciphertext_len, _plaintext_len: 0, id="flip_first_ciphertext_byte"),
        pytest.param(
            lambda _ciphertext_len, plaintext_len: plaintext_len // 2,
            id="flip_middle_ciphertext_byte",
        ),
        pytest.param(
            lambda ciphertext_len, _plaintext_len: ciphertext_len - 1,
            id="flip_last_authentication_tag_byte",
        ),
    ],
)
def test_aes_gcm_decrypt_with_tampered_ciphertext_or_tag_raises_decryption_error(
    tamper_index_resolver: Callable[[int, int], int],
) -> None:
    """Verifies that flipping even a single bit in ciphertext or GCM tag raises DecryptionError.

    Args:
        tamper_index_resolver: Function computing the byte index to flip from lengths.
    """
    # Arrange
    encryptor = DataEncryptor()
    key = secrets.token_bytes(AES_256_KEY_SIZE_BYTES)
    plaintext = b'{"entries": [{"title": "GitHub", "password": "StrongPassword!99"}]}'
    ciphertext, nonce = encryptor.encrypt(data=plaintext, key=key)

    tampered = bytearray(ciphertext)
    tamper_index = tamper_index_resolver(len(ciphertext), len(plaintext))
    tampered[tamper_index] ^= 0x01

    # Act & Assert
    with pytest.raises(DecryptionError):
        encryptor.decrypt(
            ciphertext=bytes(tampered),
            key=key,
            nonce=nonce,
        )


@pytest.mark.parametrize(
    ("encrypt_aad", "decrypt_aad"),
    [
        pytest.param(b"vault-v1", b"vault-v2", id="tampered_aad"),
        pytest.param(b"vault-v1", None, id="omitted_aad"),
        pytest.param(None, b"vault-v1", id="injected_aad"),
    ],
)
def test_aes_gcm_decrypt_with_mismatched_associated_data_raises_decryption_error(
    encrypt_aad: bytes | None,
    decrypt_aad: bytes | None,
) -> None:
    """Verifies that any mismatch in AES-GCM associated data (AAD) fails authentication.

    Args:
        encrypt_aad: Associated data bound during encryption.
        decrypt_aad: Mismatched associated data supplied during decryption.
    """
    # Arrange
    encryptor = DataEncryptor()
    key = secrets.token_bytes(AES_256_KEY_SIZE_BYTES)
    plaintext = b'{"title": "Email", "password": "MailSecret#2026"}'
    ciphertext, nonce = encryptor.encrypt(
        data=plaintext,
        key=key,
        associated_data=encrypt_aad,
    )

    # Act & Assert
    with pytest.raises(DecryptionError):
        encryptor.decrypt(
            ciphertext=ciphertext,
            key=key,
            nonce=nonce,
            associated_data=decrypt_aad,
        )


@pytest.mark.parametrize(
    ("key_factory", "nonce_factory", "expected_exception"),
    [
        pytest.param(
            lambda _orig_key: secrets.token_bytes(AES_256_KEY_SIZE_BYTES),
            lambda orig_nonce: orig_nonce,
            DecryptionError,
            id="wrong_32_byte_key",
        ),
        pytest.param(
            lambda orig_key: orig_key,
            lambda _orig_nonce: secrets.token_bytes(AES_GCM_NONCE_SIZE_BYTES),
            DecryptionError,
            id="wrong_12_byte_nonce",
        ),
        pytest.param(
            lambda _orig_key: secrets.token_bytes(16),
            lambda orig_nonce: orig_nonce,
            InvalidKeyError,
            id="invalid_16_byte_key_length",
        ),
    ],
)
def test_aes_gcm_decrypt_with_wrong_key_or_nonce_raises_decryption_error(
    key_factory: Callable[[bytes], bytes],
    nonce_factory: Callable[[bytes], bytes],
    expected_exception: type[Exception],
) -> None:
    """Verifies that decryption fails for wrong 256-bit key, wrong nonce, or invalid key size.

    Args:
        key_factory: Function returning the key to test during decryption.
        nonce_factory: Function returning the nonce to test during decryption.
        expected_exception: Expected domain exception class.
    """
    # Arrange
    encryptor = DataEncryptor()
    original_key = secrets.token_bytes(AES_256_KEY_SIZE_BYTES)
    plaintext = b'{"title": "Vault", "secret": "TopSecret#2026"}'
    ciphertext, original_nonce = encryptor.encrypt(data=plaintext, key=original_key)

    test_key = key_factory(original_key)
    test_nonce = nonce_factory(original_nonce)

    # Act & Assert
    with pytest.raises(expected_exception):
        encryptor.decrypt(
            ciphertext=ciphertext,
            key=test_key,
            nonce=test_nonce,
        )


@pytest.mark.parametrize(
    "payload_corruptor",
    [
        pytest.param(
            lambda data: {key: value for key, value in data.items() if key != "nonce"},
            id="missing_nonce_key",
        ),
        pytest.param(
            lambda data: {**data, "ciphertext": "!!!not-valid-base64!!!"},
            id="invalid_base64_ciphertext",
        ),
        pytest.param(
            lambda data: {**data, "salt": base64.b64encode(b"short8B!").decode("ascii")},
            id="truncated_salt_under_16_bytes",
        ),
        pytest.param(
            lambda data: {**data, "ciphertext": base64.b64encode(b"too_short_15b!!").decode("ascii")},
            id="truncated_ciphertext_under_16_bytes",
        ),
    ],
)
def test_encrypted_payload_base64_roundtrip_and_corrupted_file_rejection(
    payload_corruptor: Callable[[dict[str, str]], dict[str, str]],
) -> None:
    """Verifies Base64 roundtrip of EncryptedPayload and rejection of corrupted headers.

    Args:
        payload_corruptor: Function transforming a valid serialized dict into a corrupted one.
    """
    # Arrange
    original_payload = EncryptedPayload(
        ciphertext=secrets.token_bytes(32),
        nonce=secrets.token_bytes(AES_GCM_NONCE_SIZE_BYTES),
        salt=secrets.token_bytes(DEFAULT_SALT_SIZE_BYTES),
    )
    serialized = original_payload.to_dict()
    corrupted_data = payload_corruptor(serialized)

    # Act & Assert
    assert EncryptedPayload.from_dict(serialized) == original_payload
    with pytest.raises(CryptoError):
        EncryptedPayload.from_dict(corrupted_data)
