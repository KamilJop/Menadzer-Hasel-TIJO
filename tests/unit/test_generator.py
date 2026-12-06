"""Unit tests for CSPRNG password generator configuration and PasswordGenerator."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest

from core.exceptions import GeneratorError, InvalidGeneratorConfigError
from core.generator import PasswordGenerator
from core.generator_config import PasswordGeneratorConfig
from core.generator_constants import AMBIGUOUS_CHARS, MAX_GENERATION_ATTEMPTS
from core.validation_result import ValidationResult
from core.validator import PasswordValidator


@pytest.mark.parametrize(
    "config_kwargs",
    [
        pytest.param({"length": 0}, id="zero_length"),
        pytest.param({"length": -5}, id="negative_length"),
        pytest.param(
            {
                "include_lowercase": False,
                "include_uppercase": False,
                "include_digits": False,
                "include_symbols": False,
            },
            id="all_character_pools_disabled",
        ),
        pytest.param(
            {"include_symbols": True, "custom_symbols": ""},
            id="empty_custom_symbols",
        ),
    ],
)
def test_generator_config_invalid_parameters_raise_config_error(
    config_kwargs: dict[str, Any],
) -> None:
    """Verifies PasswordGeneratorConfig rejects invalid length or empty character pools.

    Args:
        config_kwargs: Keyword arguments passed to PasswordGeneratorConfig.
    """
    # Act & Assert
    with pytest.raises(InvalidGeneratorConfigError):
        PasswordGeneratorConfig(**config_kwargs)


@pytest.mark.parametrize(
    "config_kwargs",
    [
        pytest.param(
            {"length": 3, "ensure_each_selected_type": True},
            id="length_3_with_4_active_pools",
        ),
        pytest.param(
            {"length": 2, "include_symbols": False, "ensure_each_selected_type": True},
            id="length_2_with_3_active_pools",
        ),
        pytest.param(
            {
                "length": 1,
                "include_lowercase": True,
                "include_uppercase": False,
                "include_digits": True,
                "include_symbols": False,
                "ensure_each_selected_type": True,
            },
            id="length_1_with_2_active_pools",
        ),
    ],
)
def test_generator_config_length_shorter_than_active_pools_raises_config_error(
    config_kwargs: dict[str, Any],
) -> None:
    """Verifies PasswordGeneratorConfig rejects length < number of guaranteed pools.

    Args:
        config_kwargs: Conflicting length and active pool flags.
    """
    # Act & Assert
    with pytest.raises(InvalidGeneratorConfigError):
        PasswordGeneratorConfig(**config_kwargs)


@pytest.mark.parametrize(
    "requested_length",
    [
        pytest.param(4, id="min_4_chars_for_4_pools"),
        pytest.param(12, id="min_strong_12_chars"),
        pytest.param(16, id="default_16_chars"),
        pytest.param(32, id="long_32_chars"),
        pytest.param(64, id="extra_long_64_chars"),
    ],
)
def test_generator_produces_password_of_exact_requested_length(
    requested_length: int,
) -> None:
    """Verifies PasswordGenerator returns passwords of the exact requested length.

    Args:
        requested_length: Desired character count of the generated password.
    """
    # Arrange
    generator = PasswordGenerator()

    # Act
    password = generator.generate_with_options(length=requested_length)

    # Assert
    assert isinstance(password, str)
    assert len(password) == requested_length


@pytest.mark.parametrize(
    "config",
    [
        pytest.param(
            PasswordGeneratorConfig(
                length=8,
                include_lowercase=False,
                include_uppercase=False,
                include_digits=True,
                include_symbols=False,
            ),
            id="digits_only_pin",
        ),
        pytest.param(
            PasswordGeneratorConfig(
                length=16,
                include_lowercase=True,
                include_uppercase=False,
                include_digits=True,
                include_symbols=False,
            ),
            id="lowercase_and_digits",
        ),
        pytest.param(
            PasswordGeneratorConfig(
                length=16,
                include_lowercase=True,
                include_uppercase=True,
                include_digits=True,
                include_symbols=False,
            ),
            id="alphanumeric_no_symbols",
        ),
        pytest.param(
            PasswordGeneratorConfig(
                length=16,
                include_lowercase=True,
                include_uppercase=True,
                include_digits=True,
                include_symbols=True,
                custom_symbols="@#$",
            ),
            id="custom_symbols_subset",
        ),
    ],
)
def test_generator_respects_selected_character_pools_and_guarantees_inclusion(
    config: PasswordGeneratorConfig,
) -> None:
    """Verifies generated passwords contain each enabled class and exclude disabled ones.

    Args:
        config: Generator configuration defining active character pools.
    """
    # Arrange
    generator = PasswordGenerator()
    allowed_chars = set("".join(config.get_active_pools()))

    # Act
    password = generator.generate(config)

    # Assert
    assert set(password).issubset(allowed_chars)
    assert any(char.islower() for char in password) is config.include_lowercase
    assert any(char.isupper() for char in password) is config.include_uppercase
    assert any(char.isdigit() for char in password) is config.include_digits
    if config.include_symbols:
        expected_symbols = set(config.custom_symbols or "")
        assert any(char in expected_symbols for char in password)


def test_generator_excludes_ambiguous_characters_when_flag_enabled() -> None:
    """Verifies exclude_ambiguous=True strips all visually confusing glyphs across many runs."""
    # Arrange
    generator = PasswordGenerator()
    config = PasswordGeneratorConfig(length=32, exclude_ambiguous=True)
    ambiguous_set = set(AMBIGUOUS_CHARS)

    # Act
    generated_passwords = [generator.generate(config) for _ in range(50)]

    # Assert
    assert all(ambiguous_set.isdisjoint(password) for password in generated_passwords)


def test_generator_raises_error_when_validator_rejects_all_attempts() -> None:
    """Verifies PasswordGenerator stops after MAX_GENERATION_ATTEMPTS using a mock validator."""
    # Arrange
    rejected_result = MagicMock(spec=ValidationResult)
    rejected_result.is_common_or_pattern = True

    mock_validator = MagicMock(spec=PasswordValidator)
    mock_validator.validate.return_value = rejected_result

    generator = PasswordGenerator(validator=mock_validator)
    config = PasswordGeneratorConfig(length=16)

    # Act & Assert
    with pytest.raises(GeneratorError):
        generator.generate(config)

    assert mock_validator.validate.call_count == MAX_GENERATION_ATTEMPTS
