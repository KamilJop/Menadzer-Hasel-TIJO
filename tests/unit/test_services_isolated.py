"""Isolated unit tests for VaultRepository and ClipboardService using mocks and fakes."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from core.argon2_config import Argon2Config
from core.vault import Vault
from storage.interfaces import BaseFileWriter
from storage.repository import VaultRepository
from ui.services.clipboard_service import ClipboardService


class FakeClipboard:
    """In-memory test double mimicking QClipboard text/setText/clear operations."""

    def __init__(self) -> None:
        """Initializes an empty in-memory clipboard buffer."""
        self._content: str = ""

    def setText(self, text: str) -> None:  # noqa: N802
        """Stores copied text in memory.

        Args:
            text: Plaintext string to store.
        """
        self._content = text

    def text(self) -> str:
        """Returns the current clipboard content.

        Returns:
            Stored string in memory.
        """
        return self._content

    def clear(self) -> None:
        """Clears the in-memory clipboard content."""
        self._content = ""


def test_repository_save_delegates_serialized_container_to_injected_file_writer(
    populated_vault: Vault,
    fast_argon2_config: Argon2Config,
) -> None:
    """Verifies VaultRepository.save builds an encrypted container without touching disk.

    Args:
        populated_vault: Sample vault fixture containing multiple entries.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
    """
    # Arrange
    mock_writer = MagicMock(spec=BaseFileWriter)
    repository = VaultRepository(
        kdf_config=fast_argon2_config,
        file_writer=mock_writer,
    )
    target_path = Path("virtual_vault.dat")

    # Act
    saved_path = repository.save(
        vault=populated_vault,
        password="Master#Password2026!",
        file_path=target_path,
    )

    # Assert
    assert saved_path == target_path.resolve()
    mock_writer.write_bytes.assert_called_once()
    written_path, written_bytes = mock_writer.write_bytes.call_args.args
    assert written_path == target_path.resolve()

    raw_text = written_bytes.decode("utf-8")
    container = json.loads(raw_text)
    assert {"version", "ciphertext", "nonce", "salt"}.issubset(container.keys())
    assert container["version"] == VaultRepository.DEFAULT_FORMAT_VERSION
    assert all(entry.password not in raw_text for entry in populated_vault.entries)


@pytest.mark.parametrize(
    "repository_call",
    [
        pytest.param(lambda repo, _vault: repo.exists(), id="exists_without_path"),
        pytest.param(lambda repo, _vault: repo.load("Master#2026!"), id="load_without_path"),
        pytest.param(lambda repo, vault: repo.save(vault, "Master#2026!"), id="save_without_path"),
    ],
)
def test_repository_without_path_and_default_path_raises_value_error(
    repository_call: Callable[[VaultRepository, Vault], object],
    populated_vault: Vault,
    fast_argon2_config: Argon2Config,
) -> None:
    """Verifies VaultRepository operations raise ValueError when no file path is available.

    Args:
        repository_call: Callable invoking exists, load, or save without an explicit path.
        populated_vault: Sample vault fixture.
        fast_argon2_config: Lightweight Argon2id parameters fixture.
    """
    # Arrange
    repository = VaultRepository(default_path=None, kdf_config=fast_argon2_config)

    # Act & Assert
    with pytest.raises(ValueError):
        repository_call(repository, populated_vault)


def test_clipboard_service_copies_secret_and_clears_matching_content_on_timeout(
    qapp: object,
) -> None:
    """Verifies ClipboardService copies a secret, emits signals, and clears on timeout.

    Args:
        qapp: PyQt6 QApplication fixture ensuring Qt event/signal infrastructure.
    """
    # Arrange
    del qapp
    fake_clipboard = FakeClipboard()
    service = ClipboardService(clipboard_provider=lambda: fake_clipboard)
    copied_events: list[str] = []
    cleared_events: list[bool] = []
    service.text_copied.connect(copied_events.append)
    service.clipboard_cleared.connect(lambda: cleared_events.append(True))

    # Act
    copied = service.copy_text("SuperSecret#99")
    assert fake_clipboard.text() == "SuperSecret#99"
    assert service.pending_secret == "SuperSecret#99"
    cleared = service.clear_if_matches()

    # Assert
    assert copied is True
    assert cleared is True
    assert fake_clipboard.text() == ""
    assert service.pending_secret is None
    assert copied_events == ["SuperSecret#99"]
    assert cleared_events == [True]


def test_clipboard_service_preserves_clipboard_when_user_overwrote_secret(
    qapp: object,
) -> None:
    """Verifies ClipboardService does not wipe clipboard if user copied new content.

    Args:
        qapp: PyQt6 QApplication fixture ensuring Qt event/signal infrastructure.
    """
    # Arrange
    del qapp
    fake_clipboard = FakeClipboard()
    service = ClipboardService(clipboard_provider=lambda: fake_clipboard)
    cleared_events: list[bool] = []
    service.clipboard_cleared.connect(lambda: cleared_events.append(True))

    # Act
    service.copy_text("SuperSecret#99")
    fake_clipboard.setText("User personal note")
    cleared = service.clear_if_matches()

    # Assert
    assert cleared is False
    assert fake_clipboard.text() == "User personal note"
    assert service.pending_secret is None
    assert cleared_events == []
