import os

# Must be set before any app imports
os.environ.setdefault("JWT_SECRET_KEY", "test_secret_key_32_chars_minimum_12345678")
os.environ.setdefault("ADMIN_PASSWORD_HASH", "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG")
os.environ.setdefault("POSTGRES_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("QDRANT_URL", "http://localhost:6333")
os.environ.setdefault("MAX_FILE_SIZE_MB", "1")

import pytest
from app.core.config import get_settings


@pytest.fixture(autouse=True)
def clear_settings_cache():
    """Clear settings cache before each test to ensure fresh env vars."""
    get_settings.cache_clear()
    yield
