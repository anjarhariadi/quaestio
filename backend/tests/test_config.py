import os
from app.core.config import get_settings

get_settings.cache_clear()


def test_settings_defaults():
    os.environ["JWT_SECRET_KEY"] = "test_secret_key_32_chars_minimum_12345678"
    os.environ["ADMIN_PASSWORD_HASH"] = "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG"
    os.environ["POSTGRES_URL"] = "postgresql://test:test@localhost:5432/test"
    os.environ["POSTGRES_PASSWORD"] = "test"
    os.environ["QDRANT_URL"] = "http://localhost:6333"
    get_settings.cache_clear()
    settings = get_settings()
    assert settings.JWT_ALGORITHM == "HS256"
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 1440
    assert settings.QDRANT_URL == "http://localhost:6333"
    assert settings.OLLAMA_BASE_URL == "http://localhost:11434"
    assert settings.DEBUG is False
    assert isinstance(settings.allowed_origins_list, list)
    assert settings.ADMIN_PASSWORD_HASH is not None
