from core.database import SessionLocal
from core.models import Slot


def list_slots(doctor_id: str) -> list[dict]:
    with SessionLocal() as db:
        slots = db.query(Slot).filter(Slot.doctor_id == doctor_id).all()
        return [
            {"id": s.id, "doctor_id": s.doctor_id, "start": s.start.isoformat(), "booked": s.booked}
            for s in slots
        ]


def get_slot(slot_id: str) -> dict | None:
    with SessionLocal() as db:
        s = db.query(Slot).filter(Slot.id == slot_id).first()
        if not s:
            return None
        return {"id": s.id, "doctor_id": s.doctor_id, "start": s.start.isoformat(), "booked": s.booked}


def lock_slot(slot_id: str) -> dict | None:
    with SessionLocal() as db:
        s = (
            db.query(Slot)
            .filter(Slot.id == slot_id)
            .with_for_update()
            .first()
        )
        if not s:
            return None
        return {"id": s.id, "doctor_id": s.doctor_id, "booked": s.booked}
    