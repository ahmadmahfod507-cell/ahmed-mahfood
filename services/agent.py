import json
import math
import structlog
from providers.llm import LLMProvider
from core.database import SessionLocal
from core.models import Chunk
from core.embeddings import embed
from services.tools import get_available_slots, book_slot, list_all_doctors
from services.answer_tools import TOOLS

log = structlog.get_logger()


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(x * x for x in b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


class Agent:
    def __init__(self, llm: LLMProvider | None = None) -> None:
        self._llm = llm or LLMProvider()

    def _search(self, question: str, limit: int = 5) -> list[dict]:
        query_vec = embed(question)
        with SessionLocal() as db:
            chunks = db.query(Chunk).filter(Chunk.embedding.isnot(None)).all()
            scored = []
            for c in chunks:
                try:
                    vec = json.loads(c.embedding)
                    score = _cosine_similarity(query_vec, vec)
                    scored.append({"text": c.text, "section": c.section, "score": score})
                except Exception:
                    continue
            scored.sort(key=lambda x: x["score"], reverse=True)
            return scored[:limit]

    # باقي الكود زي ما هو...