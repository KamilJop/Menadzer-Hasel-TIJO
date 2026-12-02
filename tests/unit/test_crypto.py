"""Unit tests for cryptographic services (Argon2id KDF, AES-256-GCM, and payloads)."""

from __future__ import annotations

import pytest

from core.argon2_config import Argon2Config
from core.crypto_constants import AES_256_KEY_SIZE_BYTES
from core.exceptions import InvalidPasswordError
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
