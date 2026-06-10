import os
os.environ["JWT_SECRET_KEY"] = "test_secret_key_32_chars_minimum_12345678"
os.environ["ADMIN_PASSWORD_HASH"] = "$2b$12$voe..u/tZ3JbIkhF7poqzOkihAOizoRaaVoXDLswYZKPmfjV073WG"
os.environ["POSTGRES_URL"] = "postgresql://test:test@localhost:5432/test"
os.environ["POSTGRES_PASSWORD"] = "test"

from app.core.config import get_settings
get_settings.cache_clear()

from app.core.security import create_access_token
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

token = create_access_token(data={"sub": "admin"})
headers = {"Authorization": f"Bearer {token}"}


def test_upload_invalid_extension():
    response = client.post("/api/documents/upload", files={"file": ("test.exe", b"fake content", "application/x-msdownload")}, headers=headers)
    assert response.status_code == 400
    data = response.json()
    assert "file type" in data["detail"].lower()


def test_upload_file_too_large():
    settings = get_settings()
    large_content = b"x" * ((settings.MAX_FILE_SIZE_MB * 1024 * 1024) + 1)
    response = client.post("/api/documents/upload", files={"file": ("large.pdf", large_content, "application/pdf")}, headers=headers)
    assert response.status_code == 413


def test_documents_list_requires_auth():
    response = client.get("/api/documents/")
    assert response.status_code == 401


def test_admin_stats_requires_auth():
    response = client.get("/api/admin/stats")
    assert response.status_code == 401
