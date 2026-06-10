import os
from fastapi.testclient import TestClient

os.environ["JWT_SECRET_KEY"] = "test_secret_key_32_chars_minimum_12345678"
os.environ["ADMIN_PASSWORD_HASH"] = "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG"
os.environ["POSTGRES_URL"] = "postgresql://test:test@localhost:5432/test"
os.environ["POSTGRES_PASSWORD"] = "test"

from app.core.config import get_settings
get_settings.cache_clear()

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_docs_accessible():
    response = client.get("/docs")
    assert response.status_code == 200
    assert "swagger" in response.text.lower()
