"""Integration tests for full encrypted vault persistence and tamper detection workflows."""

from __future__ import annotations

import base64
import json
from pathlib import Path

import pytest

from core.argon2_config import Argon2Config
from core.category import Category
from core.entry import Entry
from core.exceptions import InvalidPasswordError, VaultCorruptedError
from core.vault import Vault
from storage.repository import VaultRepository


def test_full_vault_lifecycle_init_add_save_reload_update_remove(
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    sample_entry: Entry,
) -> None:
    """Verifies end-to-end vault CRUD lifecycle persisted with real Argon2id and AES-GCM.

    Args:
        tmp_path: Pytest temporary directory fixture for isolated disk IO.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        sample_entry: Sample credential entry fixture.
    """
    # Arrange
    vault_file = tmp_path / "vault.dat"
    master_password = "Master#Vault2026!"
    repository = VaultRepository(default_path=vault_file, kdf_config=fast_argon2_config)

    polish_entry = Entry(
        title="Bank Spółdzielczy Żółć",
        username="jan.kowalski@żółć.pl",
        password="SekretneHasło#Źdźbło99!",
        category=Category.FINANCE,
        url="https://bank.example.pl",
        notes="Notatka z polskimi znakami: ążśźęćółń",
    )

    vault = Vault()
    vault.add_entry(sample_entry)
    vault.add_entry(polish_entry)

    # Act — Save and reload initial vault
    saved_path = repository.save(vault=vault, password=master_password)
    raw_disk_text = saved_path.read_text(encoding="utf-8")
    reloaded_vault = repository.load(password=master_password)

    # Assert — Initial persistence and confidentiality
    assert repository.exists() is True
    assert "SekretneHasło#Źdźbło99!" not in raw_disk_text
    assert "Bank Spółdzielczy Żółć" not in raw_disk_text
    assert len(reloaded_vault) == 2

    loaded_polish = reloaded_vault.get_entry(polish_entry.id)
    assert loaded_polish is not None
    assert loaded_polish.title == "Bank Spółdzielczy Żółć"
    assert loaded_polish.notes == "Notatka z polskimi znakami: ążśźęćółń"

    # Act — Update one entry, remove the other, save and reload again
    updated_polish = Entry(
        id=loaded_polish.id,
        title=loaded_polish.title,
        username=loaded_polish.username,
        password="NoweHasło#PoAktualizacji2026!",
        category=loaded_polish.category,
        url=loaded_polish.url,
        notes=loaded_polish.notes,
        created_at=loaded_polish.created_at,
    )
    reloaded_vault.update_entry(updated_polish)
    reloaded_vault.remove_entry(sample_entry.id)
    repository.save(vault=reloaded_vault, password=master_password)

    final_vault = repository.load(password=master_password)

    # Assert — Final state persisted accurately
    assert len(final_vault) == 1
    assert final_vault.get_entry(sample_entry.id) is None
    final_polish = final_vault.get_entry(polish_entry.id)
    assert final_polish is not None
    assert final_polish.password == "NoweHasło#PoAktualizacji2026!"


def test_vault_load_with_wrong_master_password_raises_invalid_password_error(
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    populated_vault: Vault,
) -> None:
    """Verifies loading an encrypted vault from disk with a wrong password fails.

    Args:
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        populated_vault: Sample vault fixture containing multiple entries.
    """
    # Arrange
    vault_file = tmp_path / "vault.dat"
    repository = VaultRepository(default_path=vault_file, kdf_config=fast_argon2_config)
    repository.save(vault=populated_vault, password="Master#Vault2026!")

    # Act & Assert
    with pytest.raises(InvalidPasswordError):
        repository.load(password="Wrong#Vault2026!")


def test_vault_load_detects_bit_flip_tampering_in_encrypted_file(
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    populated_vault: Vault,
) -> None:
    """Verifies modifying a single ciphertext bit on disk is detected upon loading.

    Args:
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        populated_vault: Sample vault fixture containing multiple entries.
    """
    # Arrange
    vault_file = tmp_path / "vault.dat"
    master_password = "Master#Vault2026!"
    repository = VaultRepository(default_path=vault_file, kdf_config=fast_argon2_config)
    repository.save(vault=populated_vault, password=master_password)

    container = json.loads(vault_file.read_text(encoding="utf-8"))
    tampered_ciphertext = bytearray(base64.b64decode(container["ciphertext"]))
    tampered_ciphertext[len(tampered_ciphertext) // 2] ^= 0x01
    container["ciphertext"] = base64.b64encode(bytes(tampered_ciphertext)).decode("ascii")
    vault_file.write_text(json.dumps(container), encoding="utf-8")

    # Act & Assert
    with pytest.raises(InvalidPasswordError):
        repository.load(password=master_password)


@pytest.mark.parametrize(
    "corrupted_file_content",
    [
        pytest.param("{not-valid-json", id="invalid_json_syntax"),
        pytest.param('["not", "a", "json-object"]', id="json_array_instead_of_object"),
        pytest.param('{"version": 1, "salt": "AAAA"}', id="missing_crypto_headers"),
    ],
)
def test_vault_load_corrupted_json_header_raises_vault_corrupted_error(
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    corrupted_file_content: str,
) -> None:
    """Verifies corrupted JSON or missing crypto headers on disk raise VaultCorruptedError.

    Args:
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        corrupted_file_content: Malformed text written directly to the vault file.
    """
    # Arrange
    vault_file = tmp_path / "vault.dat"
    vault_file.write_text(corrupted_file_content, encoding="utf-8")
    repository = VaultRepository(default_path=vault_file, kdf_config=fast_argon2_config)

    # Act & Assert
    with pytest.raises(VaultCorruptedError):
        repository.load(password="Master#Vault2026!")


def test_atomic_file_write_leaves_no_temp_file_and_regenerates_salt(
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    populated_vault: Vault,
) -> None:
    """Verifies atomic saves leave no .tmp leftovers and rotate salt and nonce each write.

    Args:
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        populated_vault: Sample vault fixture containing multiple entries.
    """
    # Arrange
    vault_file = tmp_path / "vault.dat"
    master_password = "Master#Vault2026!"
    repository = VaultRepository(default_path=vault_file, kdf_config=fast_argon2_config)

    # Act
    repository.save(vault=populated_vault, password=master_password)
    first_container = json.loads(vault_file.read_text(encoding="utf-8"))

    repository.save(vault=populated_vault, password=master_password)
    second_container = json.loads(vault_file.read_text(encoding="utf-8"))

    # Assert
    assert first_container["salt"] != second_container["salt"]
    assert first_container["nonce"] != second_container["nonce"]
    assert [path.name for path in tmp_path.iterdir()] == ["vault.dat"]
