"""UI integration tests using pytest-qt (qtbot) across windows, dialogs, and disk storage."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt

from core.argon2_config import Argon2Config
from core.category import Category
from core.entry import Entry
from core.vault import Vault
from storage.encrypted_json_exporter import EncryptedJsonExporter
from storage.encrypted_json_importer import EncryptedJsonImporter
from storage.repository import VaultRepository
from ui.views.dialogs.entry_dialog import EntryDialog
from ui.views.dialogs.export_dialog import ImportDialog
from ui.views.login_window import LoginWindow
from ui.views.main_window import MainWindow
from ui.views.welcome_window import WelcomeWindow
from ui.widgets.entry_card import EntryCard


def test_welcome_and_login_windows_create_and_unlock_real_encrypted_vault(
    qtbot: Any,
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
) -> None:
    """Verifies WelcomeWindow creates an encrypted vault and LoginWindow unlocks it.

    Args:
        qtbot: pytest-qt fixture for widget lifecycle and signal synchronization.
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
    """
    # Arrange
    vault_file = tmp_path / "vault.dat"
    master_password = "Master#GuiPassword2026!"
    repository = VaultRepository(default_path=vault_file, kdf_config=fast_argon2_config)

    welcome = WelcomeWindow(vault_path=vault_file, repository=repository)
    qtbot.addWidget(welcome)

    welcome._password_input.setText(master_password)
    welcome._confirm_input.setText(master_password)

    # Act — Create encrypted vault through WelcomeWindow
    with qtbot.waitSignal(welcome.vault_created, timeout=5_000) as created_signal:
        qtbot.mouseClick(welcome._create_button, Qt.MouseButton.LeftButton)

    assert vault_file.is_file()
    assert created_signal.args[1] == master_password
    assert created_signal.args[2] == vault_file.resolve()

    # Arrange — Unlock created vault through LoginWindow
    login = LoginWindow(vault_path=vault_file, repository=repository)
    qtbot.addWidget(login)
    login._password_input.setText(master_password)

    # Act — Unlock vault
    with qtbot.waitSignal(login.vault_unlocked, timeout=5_000) as unlocked_signal:
        qtbot.mouseClick(login._unlock_button, Qt.MouseButton.LeftButton)

    # Assert
    unlocked_vault, unlocked_password, unlocked_path = unlocked_signal.args
    assert isinstance(unlocked_vault, Vault)
    assert len(unlocked_vault) == 0
    assert unlocked_password == master_password
    assert unlocked_path == vault_file.resolve()


def test_entry_dialog_and_import_dialog_validation_and_generation_flow(
    qtbot: Any,
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    populated_vault: Vault,
) -> None:
    """Verifies EntryDialog password generation and ImportDialog empty-password validation fix.

    Args:
        qtbot: pytest-qt fixture for widget lifecycle and interaction.
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        populated_vault: Sample vault fixture containing multiple entries.
    """
    # Arrange — EntryDialog generation and save flow
    entry_dialog = EntryDialog()
    qtbot.addWidget(entry_dialog)

    # Act
    qtbot.mouseClick(entry_dialog._generate_button, Qt.MouseButton.LeftButton)
    generated_password = entry_dialog._password_input.text()
    entry_dialog._title_input.setText("GitLab")
    entry_dialog._username_input.setText("dev@gitlab.example.com")
    qtbot.mouseClick(entry_dialog._save_button, Qt.MouseButton.LeftButton)

    # Assert
    assert len(generated_password) >= 12
    assert entry_dialog.result() == EntryDialog.DialogCode.Accepted
    saved_entry = entry_dialog.get_entry()
    assert saved_entry is not None
    assert saved_entry.title == "GitLab"
    assert saved_entry.password == generated_password

    # Arrange — ImportDialog empty password guard (Etap 5 fix) and valid import
    backup_file = tmp_path / "backup.enc.json"
    export_password = "Backup#DialogPassword2026!"
    EncryptedJsonExporter(kdf_config=fast_argon2_config).export_entries(
        entries=populated_vault.entries,
        destination_path=backup_file,
        password=export_password,
    )

    import_dialog = ImportDialog(
        encrypted_importer=EncryptedJsonImporter(kdf_config=fast_argon2_config),
    )
    qtbot.addWidget(import_dialog)
    import_dialog._source_input.setText(str(backup_file))

    # Act — Attempt import with empty password
    qtbot.mouseClick(import_dialog._import_button, Qt.MouseButton.LeftButton)

    # Assert — Dialog remains open and displays error
    assert import_dialog.result() != ImportDialog.DialogCode.Accepted
    assert not import_dialog._error_label.isHidden()
    assert import_dialog.get_imported_entries() == []

    # Act — Provide valid password and import
    import_dialog._password_input.setText(export_password)
    qtbot.mouseClick(import_dialog._import_button, Qt.MouseButton.LeftButton)

    # Assert
    assert import_dialog.result() == ImportDialog.DialogCode.Accepted
    assert import_dialog.get_imported_entries() == populated_vault.entries


def test_main_window_category_filtering_search_and_delete_persists_to_disk(
    qtbot: Any,
    tmp_path: Path,
    fast_argon2_config: Argon2Config,
    populated_vault: Vault,
    sample_entry: Entry,
) -> None:
    """Verifies MainWindow category filtering, search, and entry deletion persist to disk.

    Args:
        qtbot: pytest-qt fixture for widget lifecycle and interaction.
        tmp_path: Pytest temporary directory fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
        populated_vault: Sample vault fixture containing 3 entries.
        sample_entry: Primary development entry fixture inside populated_vault.
    """
    # Arrange
    vault_file = tmp_path / "vault.dat"
    master_password = "Master#MainWindow2026!"
    repository = VaultRepository(default_path=vault_file, kdf_config=fast_argon2_config)
    repository.save(vault=populated_vault, password=master_password)

    window = MainWindow(
        vault=populated_vault,
        vault_path=vault_file,
        repository=repository,
        master_password=master_password,
    )
    qtbot.addWidget(window)

    # Assert — Initial 3 cards rendered
    assert len(window.findChildren(EntryCard)) == 3

    # Act — Filter by Finance category
    window._on_category_selected(Category.FINANCE)
    qtbot.wait(10)
    finance_cards = window.findChildren(EntryCard)

    # Assert
    assert len(finance_cards) == 1
    assert finance_cards[0].entry.title == "Online Banking"

    # Act — Reset category and search by title
    window._on_category_selected(None)
    window._search_input.setText("GitHub")
    qtbot.wait(10)
    search_cards = window.findChildren(EntryCard)

    # Assert
    assert len(search_cards) == 1
    assert search_cards[0].entry.title == "GitHub"

    # Act — Delete entry without confirmation modal and verify persistence on disk
    window._delete_entry(sample_entry, confirm=False)
    reloaded_vault = repository.load(password=master_password)

    # Assert
    assert len(reloaded_vault) == 2
    assert reloaded_vault.get_entry(sample_entry.id) is None
