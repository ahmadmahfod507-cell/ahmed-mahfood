from fastapi import APIRouter, Query
from core.database import SessionLocal
from core.models import Chunk
from core.embeddings import embed

router = APIRouter()


@router.get("/search")
def search(q: str = Query(..., min_length=1), limit: int = 5) -> list[dict]:
    query_vec = embed(q)
    with SessionLocal() as db:
        chunks = (
            db.query(Chunk)
            .filter(Chunk.embedding.isnot(None))
            .order_by(Chunk.embedding.cosine_distance(query_vec))
            .limit(limit)
            .all()
        )
        return [
            {"id": c.id, "text": c.text, "section": c.section}
            for c in chunks
        ]

