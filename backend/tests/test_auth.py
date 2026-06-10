import os
os.environ["JWT_SECRET_KEY"] = "test_secret_key_32_chars_minimum_12345678"
os.environ["ADMIN_PASSWORD_HASH"] = "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG"
os.environ["POSTGRES_URL"] = "postgresql://test:test@localhost:5432/test"
os.environ["POSTGRES_PASSWORD"] = "test"

from app.core.config import get_settings
get_settings.cache_clear()

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_login_success():
    response = client.post("/api/auth/login", data={"username": "admin", "password": "test_password"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 1440 * 60


def test_login_wrong_password():
    response = client.post("/api/auth/login", data={"username": "admin", "password": "wrong_password"})
    assert response.status_code == 401


def test_login_wrong_username():
    response = client.post("/api/auth/login", data={"username": "not_admin", "password": "test_password"})
    assert response.status_code == 401
