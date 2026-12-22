import hashlib
import uuid
from pathlib import Path

from core.config import settings


class FileStore:
    def __init__(self, base_dir: Path = Path("uploads")) -> None:
        self._base_dir = base_dir
        self._base_dir.mkdir(parents=True, exist_ok=True)

    def save(self, data: bytes, ext: str) -> tuple[str, str]:
        file_id = uuid.uuid4().hex
        filename = f"{file_id}{ext}"
        path = self._base_dir / filename
        with open(path, "xb") as f:
            f.write(data)
        digest = hashlib.sha256(data).hexdigest()
        return file_id, digest

    def path(self, file_id: str, ext: str) -> Path:
        return self._base_dir / f"{file_id}{ext}"