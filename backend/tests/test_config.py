from app.core.config import get_settings


def test_settings_defaults():
    settings = get_settings()
    assert settings.JWT_ALGORITHM == "HS256"
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 1440
    assert settings.QDRANT_URL == "http://localhost:6333"
    assert settings.OLLAMA_BASE_URL == "http://localhost:11434"
    assert settings.DEBUG is False
    assert isinstance(settings.allowed_origins_list, list)
    assert settings.ADMIN_PASSWORD_HASH is not None
