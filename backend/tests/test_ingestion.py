import pytest
from pathlib import Path


def test_ingest_document_unsupported_type():
    from app.rag.ingestion import ingest_document
    with pytest.raises(ValueError, match="Unsupported file type"):
        ingest_document("test.xyz")


def test_ingest_document_file_not_found():
    from app.rag.ingestion import ingest_document
    with pytest.raises(Exception):
        ingest_document("/nonexistent/file.pdf")
