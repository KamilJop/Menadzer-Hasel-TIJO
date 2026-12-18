"""Shared pytest fixtures and environment configuration for the test suite."""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from core.argon2_config import Argon2Config
from core.category import Category
from core.entry import Entry
from core.vault import Vault


@pytest.fixture
def fast_argon2_config() -> Argon2Config:
    """Provides a lightweight Argon2id configuration for fast test execution.

    Uses minimal memory (8 MiB) and a single iteration while preserving the
    production 32-byte key length and 16-byte salt size.

    Returns:
        Configured Argon2Config instance optimized for automated tests.
    """
    return Argon2Config(
        time_cost=1,
        memory_cost=8_192,
        parallelism=1,
    )


@pytest.fixture
def sample_entry() -> Entry:
    """Creates a single deterministic credential entry for unit and integration tests.

    Returns:
        Populated Entry instance with optional fields filled in.
    """
    return Entry(
        id="11111111-1111-4111-8111-111111111111",
        title="GitHub",
        username="developer@example.com",
        password="Str0ng#GitPassword2026!",
        category=Category.DEVELOPMENT,
        url="https://github.com",
        notes="Primary developer account with 2FA enabled.",
        created_at="2026-01-15T10:00:00+00:00",
        updated_at="2026-01-15T10:00:00+00:00",
    )


@pytest.fixture
def populated_vault(sample_entry: Entry) -> Vault:
    """Creates a Vault pre-populated with diverse credential entries across categories.

    Args:
        sample_entry: Primary development credential fixture.

    Returns:
        Vault containing three distinct entries across Development, Work, and Finance.
    """
    work_entry = Entry(
        id="22222222-2222-4222-8222-222222222222",
        title="Corporate VPN",
        username="j.kowalski@corp.example.com",
        password="Vpn$ecure99!Login",
        category=Category.WORK,
        url="https://vpn.corp.example.com",
        notes="Internal network gateway.",
    )
    finance_entry = Entry(
        id="33333333-3333-4333-8333-333333333333",
        title="Online Banking",
        username="98765432",
        password="B@nkVault#4421!Secure",
        category=Category.FINANCE,
        url="https://bank.example.com",
        notes=None,
    )
    return Vault(entries=[sample_entry, work_entry, finance_entry])
