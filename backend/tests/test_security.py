import os
import pytest
from app.core.security import create_access_token, decode_token, hash_password, verify_password


def test_hash_and_verify_password():
    password = "test_password_123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong_password", hashed) is False


def test_create_and_decode_token():
    os.environ["JWT_SECRET_KEY"] = "test_secret_key_32_chars_minimum_12345678"
    os.environ["ADMIN_PASSWORD_HASH"] = "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG"
    os.environ["POSTGRES_URL"] = "postgresql://test:test@localhost:5432/test"
    os.environ["POSTGRES_PASSWORD"] = "test"

    from app.core.config import get_settings
    get_settings.cache_clear()

    data = {"sub": "admin"}
    token = create_access_token(data)
    assert isinstance(token, str)

    decoded = decode_token(token)
    assert decoded is not None
    assert decoded["sub"] == "admin"


def test_decode_invalid_token():
    os.environ["JWT_SECRET_KEY"] = "test_secret_key_32_chars_minimum_12345678"
    os.environ["ADMIN_PASSWORD_HASH"] = "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG"
    os.environ["POSTGRES_URL"] = "postgresql://test:test@localhost:5432/test"
    os.environ["POSTGRES_PASSWORD"] = "test"

    from app.core.config import get_settings
    get_settings.cache_clear()

    result = decode_token("invalid_token_string")
    assert result is None
