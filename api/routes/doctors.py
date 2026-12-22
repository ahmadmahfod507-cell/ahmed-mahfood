from fastapi import APIRouter
from repositories.doctors import list_doctors, get_doctor
from api.errors import NotFoundError

router = APIRouter()


@router.get("/doctors")
def doctors() -> list[dict]:
    return list_doctors()


@router.get("/doctors/{doctor_id}")
def doctor(doctor_id: str) -> dict:
    doc = get_doctor(doctor_id)
    if not doc:
        raise NotFoundError(f"Doctor '{doctor_id}' not found")
    return doc
