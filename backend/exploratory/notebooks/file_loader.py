from pypdf import PdfReader
from docx import Document
from pathlib import Path
import pymupdf4llm
import json

class FileLoader:
    __slots__ = "file_paths", "encoding", "save_processed"
    
    def __init__(self, file_paths: list[str] | list[Path], encoding: str = "utf-8", save_processed: bool = False):
        self.file_paths = [Path(file_path) for file_path in file_paths]
        self.encoding = encoding
        self.save_processed = save_processed
        
    
    def _load_pdf(self, path: Path):
        result = pymupdf4llm.to_markdown(path)
        
        # Save processed markdown for debugging
        if self.save_processed:
            processed_dir = Path("backend/data/processed")
            processed_dir.mkdir(parents=True, exist_ok=True)
            output_path = processed_dir / f"{path.stem}.md"
            output_path.write_text(result, encoding=self.encoding)
            print(f"Saved processed PDF to: {output_path}")
        
        return result

    def _load_docx(self, path: Path):
        doc = Document(path)
        structured_content = []
        
        for para in doc.paragraphs:
            is_bold = para.runs[0].bold if para.runs else False
            font_size = para.runs[0].font.size.pt if (para.runs and para.runs[0].font.size) else 12
            
            text = para.text.strip()
            if not text: continue

            # Heuristic: If it's Bold and short, or font > 14, treat as Header
            if (is_bold and len(text) < 100) or font_size > 14:
                structured_content.append(f"\n[HEADER] {text}")
            else:
                structured_content.append(text)
                
        return "\n".join(structured_content)

    def _load_txt(self, path: Path):
        return path.read_text(encoding="utf-8")
    
    def _load_markdown(self, path: Path):
        return path.read_text(encoding="utf-8")
    
    def load(self):
        FILE_LOADERS = {
            ".pdf": self._load_pdf,
            ".md": self._load_markdown,
            ".txt": self._load_txt,
            ".docx": self._load_docx,
            ".doc": self._load_docx
        }

        if not self.file_paths:
            raise ValueError("No file paths provided")
        
        contents = []
        for file_path in self.file_paths:
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            ext = file_path.suffix.lower()
            if ext in FILE_LOADERS:
                contents.append({
                    "content": FILE_LOADERS[ext](file_path),
                    "source": file_path.name,
                    "path": str(file_path.resolve())
                })
            else:
                raise ValueError(f"Unsupported file type: {ext}")

        return contents