"""Unit tests for password strength validation rules and PasswordValidator."""

from __future__ import annotations

import pytest

from core.rules import LengthRule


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
