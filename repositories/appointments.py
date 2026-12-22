import secrets
from core.database import SessionLocal
from core.models import Appointment


def create_appointment(doctor_id: str, slot_id: str, patient_phone: str) -> dict:
    appointment_id = f"NFC-{secrets.token_hex(3).upper()}"
    with SessionLocal() as db:
        appt = Appointment(
            id=appointment_id,
            doctor_id=doctor_id,
            slot_id=slot_id,
            patient_phone=patient_phone,
            status="booked",
        )
        db.add(appt)
        db.commit()
        return {
            "id": appt.id,
            "doctor_id": appt.doctor_id,
            "slot_id": appt.slot_id,
            "patient_phone": appt.patient_phone,
            "status": appt.status,
        }


def get_appointment(appointment_id: str) -> dict | None:
    with SessionLocal() as db:
        a = db.query(Appointment).filter(Appointment.id == appointment_id).first()
        if not a:
            return None
        return {
            "id": a.id,
            "doctor_id": a.doctor_id,
            "slot_id": a.slot_id,
            "patient_phone": a.patient_phone,
            "status": a.status,
        }


def delete_appointment(appointment_id: str) -> bool:
    with SessionLocal() as db:
        a = db.query(Appointment).filter(Appointment.id == appointment_id).first()
        if not a:
            return False
        db.delete(a)
        db.commit()
        return True
    