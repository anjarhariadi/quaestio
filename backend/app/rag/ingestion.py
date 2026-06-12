from pathlib import Path
from typing import Dict, Any
from unstructured.partition.pdf import partition_pdf
from unstructured.partition.docx import partition_docx
from unstructured.partition.text import partition_text
from unstructured.partition.md import partition_md


def ingest_document(file_path: str) -> Dict[str, Any]:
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

            if "CompositeElement" in chunk_type:
                texts.append(chunk)
                chunk_els = chunk.metadata.orig_elements
                for el in chunk_els:
                    if "Image" in str(type(el)):
                        images.append(el.metadata.image_base64)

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
        "images": [img for img in images],
        "source": path.name,
    }
