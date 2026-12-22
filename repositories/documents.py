from typing import Any
from core.database import SessionLocal
from core.models import Document, Chunk
from core.embeddings import embed_batch


def save_document(doc_id: str, data: dict[str, Any], chunks: list[dict]) -> dict[str, Any]:
    with SessionLocal() as db:
        doc = Document(
            id=doc_id,
            filename=data["filename"],
            digest=data["digest"],
            pages=data["pages"],
            chunks_count=data["chunks"],
            warnings="[]",
        )
        db.add(doc)
        db.flush()
        texts = [c["text"] for c in chunks]
        vectors = embed_batch(texts) if texts else []
        for c, v in zip(chunks, vectors):
            db.add(Chunk(
                document_id=doc_id,
                text=c["text"],
                section=c.get("section", ""),
                embedding=v,
            ))
        db.commit()
        return data


def get_document(doc_id: str) -> dict[str, Any] | None:
    with SessionLocal() as db:
        d = db.query(Document).filter(Document.id == doc_id).first()
        if not d:
            return None
        return {
            "id": d.id,
            "filename": d.filename,
            "digest": d.digest,
            "pages": d.pages,
            "chunks": d.chunks_count,
            "warnings": [],
        }


def list_documents() -> list[dict[str, Any]]:
    with SessionLocal() as db:
        return [
            {
                "id": d.id,
                "filename": d.filename,
                "digest": d.digest,
                "pages": d.pages,
                "chunks": d.chunks_count,
                "warnings": [],
            }
            for d in db.query(Document).all()
        ]


def replace_document(doc_id: str, data: dict[str, Any], chunks: list[dict]) -> dict[str, Any] | None:
    with SessionLocal() as db:
        d = db.query(Document).filter(Document.id == doc_id).first()
        if not d:
            return None
        d.filename = data["filename"]
        d.digest = data["digest"]
        d.pages = data["pages"]
        d.chunks_count = data["chunks"]
        db.flush()
        db.query(Chunk).filter(Chunk.document_id == doc_id).delete()
        texts = [c["text"] for c in chunks]
        vectors = embed_batch(texts) if texts else []
        for c, v in zip(chunks, vectors):
            db.add(Chunk(
                document_id=doc_id,
                text=c["text"],
                section=c.get("section", ""),
                embedding=v,
            ))
        db.commit()
        return data


def delete_document(doc_id: str) -> bool:
    with SessionLocal() as db:
        d = db.query(Document).filter(Document.id == doc_id).first()
        if not d:
            return False
        db.query(Chunk).filter(Chunk.document_id == doc_id).delete()
        db.delete(d)
        db.commit()
        return True
    