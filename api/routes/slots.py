from fastapi import APIRouter
from repositories.doctors import get_doctor
from repositories.slots import list_slots
from api.errors import NotFoundError

router = APIRouter()


@router.get("/doctors/{doctor_id}/slots")
def slots(doctor_id: str) -> list[dict]:
    if not get_doctor(doctor_id):
        raise NotFoundError(f"Doctor '{doctor_id}' not found")
    return [s for s in list_slots(doctor_id) if not s["booked"]]
