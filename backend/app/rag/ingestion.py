from pathlib import Path
from typing import List, Dict, Any
from unstructured.partition.pdf import partition_pdf
from unstructured.partition.docx import partition_docx
from unstructured.partition.text import partition_text
from unstructured.partition.md import partition_md


def ingest_document(file_path: str) -> Dict[str, Any]:
    """Ingest document and return texts, tables, images."""
    path = Path(file_path)
    ext = path.suffix.lower()

    texts, tables, images = [], [], []

    if ext == ".pdf":
        chunks = partition_pdf(
            filename=str(path),
            languages=["en", "id"],
            infer_table_structure=True,
            strategy="hi_res",
            extract_image_block_types=["Image"],
            extract_image_block_to_payload=True,
            chunking_strategy="by_title",
            max_characters=10000,
            combine_text_under_n_chars=2000,
            new_after_n_chars=6000,
        )
        for chunk in chunks:
            chunk_type = str(type(chunk))
            if "Table" in chunk_type:
                tables.append(chunk)
            elif "Image" in chunk_type:
                img_data = None
                if hasattr(chunk.metadata, 'image_base64'):
                    img_data = chunk.metadata.image_base64
                images.append(img_data)
            elif "CompositeElement" in chunk_type:
                texts.append(chunk)

    elif ext in [".docx", ".doc"]:
        chunks = partition_docx(
            filename=str(path),
            languages=["en", "id"],
        )
        texts = [c for c in chunks if "CompositeElement" in str(type(c))]

    elif ext == ".md":
        chunks = partition_md(filename=str(path))
        texts = chunks
    elif ext == ".txt":
        chunks = partition_text(filename=str(path))
        texts = chunks
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    return {
        "texts": texts,
        "tables": tables,
        "images": [img for img in images if img],
        "source": path.name,
    }
