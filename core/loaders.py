from pathlib import Path

import fitz  # PyMuPDF

from core.file_checks import FileCheckError


def load_pdf(path: Path) -> list[dict]:
    blocks = []
    with fitz.open(path) as doc:
        if doc.page_count > 50:
            raise FileCheckError("Too many pages", status_code=422)
        for page_num in range(doc.page_count):
            text = doc[page_num].get_text("text")
            if text.strip():
                blocks.append({"text": text, "page": page_num + 1})
    return blocks


def load_markdown(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    blocks = []
    current_heading = "Introduction"
    current_lines: list[str] = []

    for line in text.splitlines():
        if line.startswith("#"):
            if current_lines:
                blocks.append({"text": "\n".join(current_lines), "section": current_heading})
                current_lines = []
            current_heading = line.lstrip("#").strip() or "Untitled"
        else:
            current_lines.append(line)

    if current_lines:
        blocks.append({"text": "\n".join(current_lines), "section": current_heading})

    return blocks


def load_text(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    return [{"text": text, "section": "Text"}]


def load(path: Path) -> list[dict]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return load_pdf(path)
    if ext == ".md":
        return load_markdown(path)
    if ext == ".txt":
        return load_text(path)
    raise FileCheckError(f"Unsupported: {ext}", status_code=415)
