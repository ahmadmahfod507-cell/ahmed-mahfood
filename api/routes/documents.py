from fastapi import APIRouter, File, HTTPException, UploadFile

from core.chunking import chunk_text
from core.file_checks import check_content, check_extension, check_size, FileCheckError
from core.file_store import FileStore
from core.loaders import load
from repositories.documents import (
    save_document,
    list_documents,
    get_document,
    replace_document,
)
from api.errors import NotFoundError

router = APIRouter()
store = FileStore()


@router.post("/documents")
async def upload(file: UploadFile = File(...)) -> dict:
    try:
        ext = check_extension(file.filename or "")
        data = await file.read()
        check_size(len(data))
        check_content(data, ext)

        file_id, digest = store.save(data, ext)
        path = store.path(file_id, ext)

        blocks = load(path)
        chunks = []
        for block in blocks:
            for chunk in chunk_text(block["text"]):
                chunks.append({"text": chunk, "section": block.get("section", "")})

        doc = {
            "id": file_id,
            "filename": file.filename,
            "digest": digest,
            "pages": len(blocks),
            "chunks": len(chunks),
            "warnings": [],
        }
        save_document(file_id, doc, chunks)
        return doc
    except FileCheckError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


@router.get("/documents")
def list_docs() -> list[dict]:
    return list_documents()


@router.get("/documents/{doc_id}")
def get_doc(doc_id: str) -> dict:
    doc = get_document(doc_id)
    if not doc:
        raise NotFoundError(f"Document '{doc_id}' not found")
    return doc


@router.put("/documents/{doc_id}")
async def update_doc(doc_id: str, file: UploadFile = File(...)) -> dict:
    try:
        ext = check_extension(file.filename or "")
        data = await file.read()
        check_size(len(data))
        check_content(data, ext)

        _, digest = store.save(data, ext)
        blocks = load(store.path(doc_id, ext))
        chunks = []
        for block in blocks:
            for chunk in chunk_text(block["text"]):
                chunks.append({"text": chunk, "section": block.get("section", "")})

        doc = {
            "id": doc_id,
            "filename": file.filename,
            "digest": digest,
            "pages": len(blocks),
            "chunks": len(chunks),
            "warnings": [],
        }
        updated = replace_document(doc_id, doc, chunks)
        if not updated:
            raise NotFoundError(f"Document '{doc_id}' not found")
        return updated
    except FileCheckError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)
    