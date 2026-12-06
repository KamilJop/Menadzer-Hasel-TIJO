"""Integration tests for encrypted and plaintext JSON export/import workflows."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from core.argon2_config import Argon2Config
from core.category import Category
from core.exceptions import InvalidPasswordError
from core.vault import Vault
from storage.encrypted_json_exporter import EncryptedJsonExporter
from storage.encrypted_json_importer import EncryptedJsonImporter
from storage.plaintext_json_exporter import PlaintextJsonExporter
from storage.plaintext_json_importer import PlaintextJsonImporter


def test_encrypted_json_export_and_import_roundtrip_restores_all_entries(
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    populated_vault: Vault,
) -> None:
    """Verifies encrypted JSON backup hides secrets on disk and restores all entries.

    Args:
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        populated_vault: Sample vault fixture containing multiple entries.
    """
    # Arrange
    backup_file = tmp_path / "backup.enc.json"
    export_password = "Export#BackupPassword2026!"
    exporter = EncryptedJsonExporter(kdf_config=fast_argon2_config)
    importer = EncryptedJsonImporter(kdf_config=fast_argon2_config)

    # Act
    saved_path = exporter.export_entries(
        entries=populated_vault.entries,
        destination_path=backup_file,
        password=export_password,
    )
    raw_text = saved_path.read_text(encoding="utf-8")
    container = json.loads(raw_text)
    restored_entries = importer.import_entries(
        source_path=saved_path,
        password=export_password,
    )

    # Assert
    assert container["export_type"] == EncryptedJsonExporter.EXPORT_TYPE
    assert container["kdf"] == "Argon2id"
    assert container["cipher"] == "AES-256-GCM"
    assert all(entry.password not in raw_text for entry in populated_vault.entries)
    assert all(entry.title not in raw_text for entry in populated_vault.entries)
    assert restored_entries == populated_vault.entries


def test_encrypted_json_import_with_wrong_export_password_raises_error(
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    populated_vault: Vault,
) -> None:
    """Verifies importing an encrypted backup with a wrong password raises InvalidPasswordError.

    Args:
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        populated_vault: Sample vault fixture containing multiple entries.
    """
    # Arrange
    backup_file = tmp_path / "backup.enc.json"
    exporter = EncryptedJsonExporter(kdf_config=fast_argon2_config)
    importer = EncryptedJsonImporter(kdf_config=fast_argon2_config)
    exporter.export_entries(
        entries=populated_vault.entries,
        destination_path=backup_file,
        password="CorrectBackupPassword#2026!",
    )

    # Act & Assert
    with pytest.raises(InvalidPasswordError):
        importer.import_entries(
            source_path=backup_file,
            password="WrongBackupPassword#2026!",
        )


def test_plaintext_json_export_and_import_roundtrip_preserves_metadata(
    tmp_path: Path,
    populated_vault: Vault,
) -> None:
    """Verifies plaintext JSON export writes metadata and re-imports entries losslessly.

    Args:
        tmp_path: Pytest temporary directory fixture.
        populated_vault: Sample vault fixture containing multiple entries.
    """
    # Arrange
    export_file = tmp_path / "export_plain.json"
    exporter = PlaintextJsonExporter()
    importer = PlaintextJsonImporter()

    # Act
    saved_path = exporter.export_entries(
        entries=populated_vault.entries,
        destination_path=export_file,
    )
    payload = json.loads(saved_path.read_text(encoding="utf-8"))
    restored_entries = importer.import_entries(source_path=saved_path)

    # Assert
    assert payload["format_version"] == PlaintextJsonExporter.DEFAULT_FORMAT_VERSION
    assert payload["export_type"] == PlaintextJsonExporter.EXPORT_TYPE
    assert payload["entries_count"] == len(populated_vault.entries)
    assert restored_entries == populated_vault.entries


def test_plaintext_json_importer_normalizes_external_browser_export_format(
    tmp_path: Path,
) -> None:
    """Verifies PlaintextJsonImporter normalizes browser-style fields and loads into Vault.

    Args:
        tmp_path: Pytest temporary directory fixture.
    """
    # Arrange
    browser_export = tmp_path / "browser_passwords.json"
    browser_export.write_text(
        json.dumps(
            [
                {
                    "name": "Gmail",
                    "login": "jan.kowalski@gmail.com",
                    "password": "Mail#Password1!",
                    "url": "https://mail.google.com",
                },
                {
                    "name": "Jira",
                    "user": "j.kowalski",
                    "password": "Work#Password2!",
                },
            ]
        ),
        encoding="utf-8",
    )
    importer = PlaintextJsonImporter()
    vault = Vault()

    # Act
    imported_entries = importer.import_entries(source_path=browser_export)
    for entry in imported_entries:
        vault.add_entry(entry)

    # Assert
    assert len(vault) == 2
    assert vault.entries[0].title == "Gmail"
    assert vault.entries[0].username == "jan.kowalski@gmail.com"
    assert vault.entries[0].category is Category.OTHER
    assert vault.entries[1].title == "Jira"
    assert vault.entries[1].username == "j.kowalski"
    assert vault.entries[1].category is Category.OTHER
