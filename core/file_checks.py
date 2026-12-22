from pathlib import Path

ALLOWED_EXTENSIONS = {".pdf", ".md", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PAGES = 50


class FileCheckError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def check_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise FileCheckError(f"Unsupported file type: {ext}", status_code=415)
    return ext


def check_size(size: int) -> None:
    if size == 0:
        raise FileCheckError("File is empty", status_code=422)
    if size > MAX_FILE_SIZE:
        raise FileCheckError(f"File too large: {size} bytes", status_code=413)


def check_content(data: bytes, ext: str) -> None:
    if ext == ".pdf" and not data.startswith(b"%PDF"):
        raise FileCheckError("Not a valid PDF", status_code=422)
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        raise FileCheckError("File is not valid UTF-8", status_code=422)