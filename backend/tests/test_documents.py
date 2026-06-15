import os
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
    max_size_mb = int(os.environ.get("MAX_FILE_SIZE_MB", "1"))
    large_content = b"x" * ((max_size_mb * 1024 * 1024) + 1)
    response = client.post("/api/documents/upload", files={"file": ("large.pdf", large_content, "application/pdf")}, headers=headers)
    assert response.status_code == 413


def test_documents_list_requires_auth():
    response = client.get("/api/documents/")
    assert response.status_code == 401


def test_admin_stats_requires_auth():
    response = client.get("/api/admin/stats")
    assert response.status_code == 401
