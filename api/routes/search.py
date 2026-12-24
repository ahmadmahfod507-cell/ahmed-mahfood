from fastapi import APIRouter, Query
from core.database import SessionLocal
from core.models import Chunk
from core.embeddings import embed
import json
import math

router = APIRouter()


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(x * x for x in b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


@router.get("/search")
def search(q: str = Query(..., min_length=1), limit: int = 5) -> list[dict]:
    query_vec = embed(q)
    with SessionLocal() as db:
        chunks = db.query(Chunk).filter(Chunk.embedding.isnot(None)).all()
        scored = []
        for c in chunks:
            try:
                vec = json.loads(c.embedding)
                score = _cosine_similarity(query_vec, vec)
                scored.append({"id": c.id, "text": c.text, "section": c.section, "score": score})
            except Exception:
                continue
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]