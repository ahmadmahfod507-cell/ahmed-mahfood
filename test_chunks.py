from pathlib import Path
from core.loaders import load
from core.chunking import chunk_text

blocks = load(Path("clinic_info.md"))
for i, b in enumerate(blocks):
    chunks = chunk_text(b["text"])
    print(f"Block {i}: {len(b['text'])} chars -> {len(chunks)} chunks")
