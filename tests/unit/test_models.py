"""Unit tests for domain models (Entry, Category, and Vault)."""

from __future__ import annotations

import pytest

from core.category import Category
from core.entry import Entry
from core.exceptions import (
    DuplicateEntryError,
    EntryNotFoundError,
    InvalidEntryError,
)
from core.vault import Vault


@pytest.mark.parametrize(
    ("title", "username", "password", "category", "url", "notes"),
    [
        pytest.param(
            "Online Banking",
            "jan.kowalski@bank.example.com",
            "B@nk#Secret2026!",
            Category.FINANCE,
            "https://bank.example.com",
            "Main checking account",
            id="full_fields",
        ),
        pytest.param(
            "Local SSH Key",
            "root",
            "Ssh$Key#9912!Pass",
            Category.DEVELOPMENT,
            None,
            None,
            id="minimal_optional_none",
        ),
        pytest.param(
            "Poczta Służbowa — Zażółć",
            "żółć@firma.pl",
            "Hasło#Gęślą!🔒2026",
            Category.WORK,
            "https://poczta.firma.pl/logowanie",
            "Kody zapasowe: ĄĆĘŁŃÓŚŹŻ",
            id="unicode_and_special_chars",
        ),
        pytest.param(
            "Home Wi-Fi Router",
            "admin",
            "WiFi*Router^7788",
            Category.OTHER,
            "http://192.168.1.1",
            None,
            id="default_other_category",
        ),
    ],
)
def test_entry_to_dict_and_from_dict_preserves_all_fields(
    title: str,
    username: str,
    password: str,
    category: Category,
    url: str | None,
    notes: str | None,
) -> None:
    """Verifies lossless serialization and deserialization roundtrip for Entry models.

    Args:
        title: Service or account title.
        username: Account username or email.
        password: Plaintext credential password.
        category: Assigned Category enum member.
        url: Optional service URL.
        notes: Optional descriptive notes.
    """
    # Arrange
    original_entry = Entry(
        id="550e8400-e29b-41d4-a716-446655440000",
        title=title,
        username=username,
        password=password,
        category=category,
        url=url,
        notes=notes,
        created_at="2026-03-01T12:00:00+00:00",
        updated_at="2026-03-02T15:30:00+00:00",
    )

    # Act
    serialized_data = original_entry.to_dict()
    restored_entry = Entry.from_dict(serialized_data)

    # Assert
    assert serialized_data["category"] == category.value
    assert restored_entry == original_entry
    assert restored_entry.password == password


@pytest.mark.parametrize(
    ("incomplete_payload", "expected_missing_key"),
    [
        pytest.param(
            {"username": "user@example.com", "password": "Secret#123"},
            "title",
            id="missing_title",
        ),
        pytest.param(
            {"title": "GitHub", "password": "Secret#123"},
            "username",
            id="missing_username",
        ),
        pytest.param(
            {"title": "GitHub", "username": "user@example.com"},
            "password",
            id="missing_password",
        ),
        pytest.param(
            {},
            "title",
            id="empty_payload",
        ),
    ],
)
def test_entry_from_dict_missing_required_field_raises_invalid_entry_error(
    incomplete_payload: dict[str, str],
    expected_missing_key: str,
) -> None:
    """Verifies that Entry.from_dict raises InvalidEntryError when mandatory keys are absent.

    Args:
        incomplete_payload: Dictionary missing one or more required credential keys.
        expected_missing_key: Name of the first missing key expected in the error message.
    """
    # Arrange
    payload = dict(incomplete_payload)

    # Act
    with pytest.raises(InvalidEntryError) as exc_info:
        Entry.from_dict(payload)

    # Assert
    assert expected_missing_key in str(exc_info.value)


@pytest.mark.parametrize(
    "category_payload",
    [
        pytest.param({}, id="missing_category_key"),
        pytest.param({"category": "CryptoWallet"}, id="unknown_category_name"),
        pytest.param({"category": ""}, id="empty_category_string"),
        pytest.param({"category": None}, id="none_category_value"),
    ],
)
def test_entry_from_dict_invalid_or_missing_category_defaults_to_other(
    category_payload: dict[str, str | None],
) -> None:
    """Verifies that unrecognized or omitted categories safely fall back to Category.OTHER.

    Args:
        category_payload: Partial dictionary representing missing or invalid category input.
    """
    # Arrange
    payload: dict[str, object] = {
        "title": "Hardware Wallet",
        "username": "satoshi",
        "password": "Str0ng#SeedPhrase2026!",
        **category_payload,
    }

    # Act
    restored_entry = Entry.from_dict(payload)

    # Assert
    assert restored_entry.category == Category.OTHER


def test_entry_repr_masks_plaintext_password(sample_entry: Entry) -> None:
    """Verifies that string representations of Entry omit the plaintext password.

    Args:
        sample_entry: Deterministic Entry fixture containing a secret password.
    """
    # Arrange
    secret_password = sample_entry.password

    # Act
    repr_output = repr(sample_entry)
    str_output = str(sample_entry)

    # Assert
    assert sample_entry.title in repr_output
    assert sample_entry.username in repr_output
    assert secret_password not in repr_output
    assert secret_password not in str_output


@pytest.mark.parametrize(
    ("conflicting_id", "title", "username", "category"),
    [
        pytest.param(
            "11111111-1111-4111-8111-111111111111",
            "First Slot Collision",
            "first@example.com",
            Category.SOCIAL_MEDIA,
            id="collision_at_first_position",
        ),
        pytest.param(
            "22222222-2222-4222-8222-222222222222",
            "Middle Slot Collision",
            "middle@example.com",
            Category.SHOPPING,
            id="collision_at_middle_position",
        ),
        pytest.param(
            "33333333-3333-4333-8333-333333333333",
            "Last Slot Collision",
            "last@example.com",
            Category.GAMING,
            id="collision_at_last_position",
        ),
        pytest.param(
            "11111111-1111-4111-8111-111111111111",
            "GitHub",
            "developer@example.com",
            Category.DEVELOPMENT,
            id="exact_clone_reinsertion",
        ),
    ],
)
def test_vault_add_duplicate_entry_id_raises_duplicate_entry_error(
    populated_vault: Vault,
    conflicting_id: str,
    title: str,
    username: str,
    category: Category,
) -> None:
    """Verifies that adding an Entry with any existing ID in Vault raises DuplicateEntryError.

    Args:
        populated_vault: Fixture containing three entries at start, middle, and end positions.
        conflicting_id: UUID matching an entry already stored in the vault.
        title: Candidate entry title.
        username: Candidate entry username.
        category: Candidate entry category.
    """
    # Arrange
    initial_count = len(populated_vault)
    original_snapshot = populated_vault.get_entry(conflicting_id)
    duplicate_entry = Entry(
        id=conflicting_id,
        title=title,
        username=username,
        password="New#ConflictingPassword99!",
        category=category,
    )

    # Act
    with pytest.raises(DuplicateEntryError) as exc_info:
        populated_vault.add_entry(duplicate_entry)

    # Assert
    assert exc_info.value.entry_id == conflicting_id
    assert len(populated_vault) == initial_count
    assert populated_vault.get_entry(conflicting_id) == original_snapshot


@pytest.mark.parametrize(
    ("operation", "argument", "expected_exception"),
    [
        pytest.param(
            "update_entry",
            Entry(
                id="99999999-9999-4999-8999-999999999999",
                title="Ghost Account",
                username="ghost@example.com",
                password="Ghost#Password123!",
            ),
            EntryNotFoundError,
            id="update_nonexistent_entry",
        ),
        pytest.param(
            "remove_entry",
            "99999999-9999-4999-8999-999999999999",
            EntryNotFoundError,
            id="remove_nonexistent_id",
        ),
        pytest.param(
            "add_entry",
            {"title": "Raw Dict"},
            TypeError,
            id="add_invalid_type_dict",
        ),
        pytest.param(
            "get_entry",
            12345,
            TypeError,
            id="get_invalid_type_int",
        ),
        pytest.param(
            "update_entry",
            None,
            TypeError,
            id="update_invalid_type_none",
        ),
        pytest.param(
            "remove_entry",
            98765,
            TypeError,
            id="remove_invalid_type_int",
        ),
    ],
)
def test_vault_operations_on_nonexistent_or_invalid_inputs_raise_errors(
    populated_vault: Vault,
    operation: str,
    argument: object,
    expected_exception: type[Exception],
) -> None:
    """Verifies defensive guard clauses and not-found errors across Vault operations.

    Args:
        populated_vault: Pre-populated Vault fixture with three valid entries.
        operation: Name of the Vault method under test.
        argument: Invalid or non-existent input passed to the method.
        expected_exception: Exception class expected to be raised.
    """
    # Arrange
    initial_entries = list(populated_vault.entries)
    target_method = getattr(populated_vault, operation)

    # Act
    with pytest.raises(expected_exception):
        target_method(argument)

    # Assert
    assert populated_vault.entries == initial_entries


@pytest.mark.parametrize(
    ("target_category", "expected_titles"),
    [
        pytest.param(
            Category.WORK,
            ["Corporate VPN", "Company Jira"],
            id="multiple_work_entries",
        ),
        pytest.param(
            Category.DEVELOPMENT,
            ["GitHub", "Docker Hub"],
            id="multiple_dev_entries",
        ),
        pytest.param(
            Category.FINANCE,
            ["Online Banking"],
            id="single_finance_entry",
        ),
        pytest.param(
            Category.GAMING,
            [],
            id="empty_gaming_category",
        ),
    ],
)
def test_vault_get_entries_by_category_filters_accurately(
    populated_vault: Vault,
    target_category: Category,
    expected_titles: list[str],
) -> None:
    """Verifies that Vault.get_entries_by_category returns only matching entries.

    Args:
        populated_vault: Base Vault fixture extended with additional entries.
        target_category: Category enum member used as the filter criterion.
        expected_titles: Ordered list of entry titles expected in the result.
    """
    # Arrange
    populated_vault.add_entry(
        Entry(
            title="Company Jira",
            username="j.kowalski@corp.example.com",
            password="Jira#Password2026!",
            category=Category.WORK,
        )
    )
    populated_vault.add_entry(
        Entry(
            title="Docker Hub",
            username="dev_containers",
            password="Docker#Password2026!",
            category=Category.DEVELOPMENT,
        )
    )

    # Act
    filtered_entries = populated_vault.get_entries_by_category(target_category)

    # Assert
    assert [entry.title for entry in filtered_entries] == expected_titles
    assert all(entry.category == target_category for entry in filtered_entries)
