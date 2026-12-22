from core.database import SessionLocal
from core.models import Doctor


def list_doctors() -> list[dict]:
    with SessionLocal() as db:
        return [
            {"id": d.id, "name": d.name, "specialty": d.specialty}
            for d in db.query(Doctor).all()
        ]


def get_doctor(doctor_id: str) -> dict | None:
    with SessionLocal() as db:
        d = db.query(Doctor).filter(Doctor.id == doctor_id).first()
        if not d:
            return None
        return {"id": d.id, "name": d.name, "specialty": d.specialty}
    