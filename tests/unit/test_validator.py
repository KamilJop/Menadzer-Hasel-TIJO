"""Unit tests for password strength validation rules and PasswordValidator."""

from __future__ import annotations

import math

import pytest

from core.rules import (
    CharacterDiversityRule,
    CommonPasswordRule,
    EntropyRule,
    LengthRule,
    SequenceAndRepetitionRule,
)
from core.strength_level import StrengthLevel
from core.validator import PasswordValidator


@pytest.mark.parametrize(
    ("length", "expected_passed", "expected_penalty", "expect_feedback"),
    [
        pytest.param(0, False, 40, True, id="empty_0_chars"),
        pytest.param(8, False, 24, True, id="short_8_chars"),
        pytest.param(11, False, 6, True, id="just_below_min_11_chars"),
        pytest.param(12, True, 0, True, id="exact_min_12_chars"),
        pytest.param(15, True, 0, True, id="just_below_recommended_15_chars"),
        pytest.param(16, True, 0, False, id="exact_recommended_16_chars"),
    ],
)
def test_length_rule_boundary_values_and_penalties(
    length: int,
    expected_passed: bool,
    expected_penalty: int,
    expect_feedback: bool,
) -> None:
    """Verifies LengthRule boundary thresholds (12 and 16 chars) and penalty calculation.

    Args:
        length: Password character count under test.
        expected_passed: Expected pass/fail status against minimum length.
        expected_penalty: Expected score penalty deducted by the rule.
        expect_feedback: Whether an actionable feedback message is expected.
    """
    # Arrange
    rule = LengthRule()
    password = "a" * length

    # Act
    result = rule.evaluate(password)

    # Assert
    assert result.is_passed is expected_passed
    assert result.penalty == expected_penalty
    assert bool(result.feedback) is expect_feedback
    assert result.metadata["length"] == length


@pytest.mark.parametrize(
    ("password", "expected_passed", "expected_penalty", "expected_missing_count"),
    [
        pytest.param("    ", False, 40, 4, id="only_spaces_0_classes"),
        pytest.param("abcdefgh", False, 30, 3, id="only_lowercase_1_class"),
        pytest.param("AbCdEfGh", False, 20, 2, id="lower_and_upper_2_classes"),
        pytest.param("AbCd1234", False, 10, 1, id="alphanumeric_3_classes"),
        pytest.param("AbCd1234!@", True, 0, 0, id="all_4_character_classes"),
    ],
)
def test_character_diversity_rule_penalties_for_missing_classes(
    password: str,
    expected_passed: bool,
    expected_penalty: int,
    expected_missing_count: int,
) -> None:
    """Verifies CharacterDiversityRule penalties across 0 to 4 character classes.

    Args:
        password: Input password containing selected character classes.
        expected_passed: Expected pass/fail status for all 4 required classes.
        expected_penalty: Expected score penalty (10 points per missing class).
        expected_missing_count: Expected number of missing character categories.
    """
    # Arrange
    rule = CharacterDiversityRule()

    # Act
    result = rule.evaluate(password)

    # Assert
    assert result.is_passed is expected_passed
    assert result.penalty == expected_penalty
    assert len(result.metadata["missing_categories"]) == expected_missing_count


@pytest.mark.parametrize(
    ("password", "expected_pool_size", "expected_passed"),
    [
        pytest.param("123456", 10, False, id="digits_only_pool_10"),
        pytest.param("abcdefghij", 26, True, id="lowercase_only_pool_26"),
        pytest.param("AbCd1234EfGh", 62, True, id="alphanumeric_pool_62"),
        pytest.param("AbCd1234!@EfGh#$", 94, True, id="full_printable_pool_94"),
    ],
)
def test_entropy_rule_calculates_expected_shannon_bits(
    password: str,
    expected_pool_size: int,
    expected_passed: bool,
) -> None:
    """Verifies EntropyRule pool size detection and bit entropy calculation formula.

    Args:
        password: Input password spanning a specific character pool.
        expected_pool_size: Expected keyspace alphabet size R.
        expected_passed: Expected pass/fail status against minimum 36.0 bits.
    """
    # Arrange
    rule = EntropyRule()
    expected_entropy = round(len(password) * math.log2(expected_pool_size), 2)

    # Act
    result = rule.evaluate(password)

    # Assert
    assert result.metadata["pool_size"] == expected_pool_size
    assert result.metadata["entropy_bits"] == pytest.approx(expected_entropy, abs=1e-2)
    assert result.is_passed is expected_passed


@pytest.mark.parametrize(
    ("password", "expected_passed", "expected_penalty", "expected_common_flag"),
    [
        pytest.param("password", False, 80, True, id="lowercase_dictionary_password"),
        pytest.param("PaSsWoRd", False, 80, True, id="mixed_case_dictionary_password"),
        pytest.param("QWERTY", False, 80, True, id="uppercase_dictionary_password"),
        pytest.param("V#8xKp!2mQ9zLr", True, 0, False, id="unique_non_dictionary_password"),
    ],
)
def test_common_password_rule_flags_dictionary_variants(
    password: str,
    expected_passed: bool,
    expected_penalty: int,
    expected_common_flag: bool,
) -> None:
    """Verifies CommonPasswordRule detects common passwords case-insensitively.

    Args:
        password: Input password to check against the common passwords dictionary.
        expected_passed: Expected pass/fail status.
        expected_penalty: Expected score penalty (80 for match, 0 otherwise).
        expected_common_flag: Expected boolean value of is_common_or_pattern metadata.
    """
    # Arrange
    rule = CommonPasswordRule()

    # Act
    result = rule.evaluate(password)

    # Assert
    assert result.is_passed is expected_passed
    assert result.penalty == expected_penalty
    assert result.metadata["is_common_or_pattern"] is expected_common_flag


@pytest.mark.parametrize(
    ("password", "expected_passed", "expected_pattern_type", "expected_min_penalty"),
    [
        pytest.param("X#9aaaK2!", False, "consecutive_repetitions", 15, id="repeated_chars_aaa"),
        pytest.param("M9!qwerty#2", False, "sequential_pattern", 15, id="keyboard_row_qwerty"),
        pytest.param("K!mP1234@x", False, "sequential_pattern", 15, id="numeric_sequence_1234"),
        pytest.param("K9!mP2#xR7@v", True, None, 0, id="clean_random_like_password"),
    ],
)
def test_sequence_and_repetition_rule_detects_patterns(
    password: str,
    expected_passed: bool,
    expected_pattern_type: str | None,
    expected_min_penalty: int,
) -> None:
    """Verifies SequenceAndRepetitionRule detects repeated characters and keyboard sequences.

    Args:
        password: Input password under inspection.
        expected_passed: Expected pass/fail status.
        expected_pattern_type: Expected pattern category in metadata, or None when clean.
        expected_min_penalty: Minimum expected penalty points deducted.
    """
    # Arrange
    rule = SequenceAndRepetitionRule()

    # Act
    result = rule.evaluate(password)

    # Assert
    assert result.is_passed is expected_passed
    assert result.penalty >= expected_min_penalty
    assert result.metadata["is_common_or_pattern"] is (not expected_passed)
    if expected_pattern_type is None:
        assert result.metadata["detected_patterns"] == []
        assert result.penalty == 0
    else:
        assert expected_pattern_type in result.metadata["detected_patterns"]


def test_validator_handles_empty_password_with_zero_score() -> None:
    """Verifies PasswordValidator clamps empty password score to 0 and VERY_WEAK."""
    # Arrange
    validator = PasswordValidator.create_default()

    # Act
    result = validator.validate("")

    # Assert
    assert result.score == 0
    assert result.level is StrengthLevel.VERY_WEAK
    assert result.entropy_bits == 0.0
    assert result.is_acceptable() is False
    assert len(result.feedback) > 0


@pytest.mark.parametrize(
    ("password", "expected_level", "min_score", "max_score"),
    [
        pytest.param("12345", StrengthLevel.VERY_WEAK, 0, 20, id="very_weak_short_digits"),
        pytest.param("kxmzptq", StrengthLevel.WEAK, 21, 40, id="weak_short_lowercase"),
        pytest.param("abxkmzptqr", StrengthLevel.FAIR, 41, 60, id="fair_medium_lowercase"),
        pytest.param("KxMzPtQrWvBn", StrengthLevel.STRONG, 61, 80, id="strong_mixed_case"),
        pytest.param("Kx9!Mz2@Pt7#Qr4$", StrengthLevel.VERY_STRONG, 81, 100, id="very_strong_full_pool"),
    ],
)
def test_validator_classifies_passwords_across_strength_levels(
    password: str,
    expected_level: StrengthLevel,
    min_score: int,
    max_score: int,
) -> None:
    """Verifies PasswordValidator maps aggregated scores to all five StrengthLevel tiers.

    Args:
        password: Representative password targeting a specific strength tier.
        expected_level: Expected StrengthLevel enum classification.
        min_score: Lower bound (inclusive) of the tier score range.
        max_score: Upper bound (inclusive) of the tier score range.
    """
    # Arrange
    validator = PasswordValidator.create_default()

    # Act
    result = validator.validate(password)

    # Assert
    assert result.level is expected_level
    assert min_score <= result.score <= max_score


@pytest.mark.parametrize(
    "password",
    [
        pytest.param("Kx9!Qwerty@2Mz7#Lp", id="long_password_with_qwerty"),
        pytest.param("Vx8#Km12345@Pz9!Qr", id="long_password_with_12345"),
        pytest.param("Mx4!Kppp9@Zq2#Rt7$", id="long_password_with_triple_repeat"),
    ],
)
def test_validation_result_rejects_long_password_containing_common_pattern(
    password: str,
) -> None:
    """Verifies long, diverse passwords are still rejected when embedding a known pattern.

    Args:
        password: 18-character password with all 4 classes containing a predictable pattern.
    """
    # Arrange
    validator = PasswordValidator.create_default()

    # Act
    result = validator.validate(password)

    # Assert
    assert result.level >= StrengthLevel.FAIR
    assert result.is_common_or_pattern is True
    assert result.is_acceptable() is False
