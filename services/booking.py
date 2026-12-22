import secrets
from core.database import SessionLocal
from core.models import Appointment, Slot
from repositories.doctors import get_doctor
from api.errors import NotFoundError, ConflictError


class BookingService:
    def book(
        self,
        doctor_id: str,
        slot_id: str,
        patient_phone: str,
        idempotency_key: str | None = None,
    ) -> dict:
        if not get_doctor(doctor_id):
            raise NotFoundError(f"Doctor '{doctor_id}' not found")

        with SessionLocal() as db:
            slot = (
                db.query(Slot)
                .filter(Slot.id == slot_id)
                .with_for_update()
                .first()
            )
            if not slot:
                raise NotFoundError(f"Slot '{slot_id}' not found")

            if idempotency_key:
                existing = (
                    db.query(Appointment)
                    .filter(Appointment.idempotency_key == idempotency_key)
                    .first()
                )
                if existing:
                    return self._to_dict(existing)

            if slot.booked:
                raise ConflictError(f"Slot '{slot_id}' is already booked")

            slot.booked = True
            appointment_id = f"NFC-{secrets.token_hex(3).upper()}"
            appt = Appointment(
                id=appointment_id,
                doctor_id=doctor_id,
                slot_id=slot_id,
                patient_phone=patient_phone,
                status="booked",
                idempotency_key=idempotency_key,
            )
            db.add(appt)
            db.commit()
            db.refresh(appt)
            return self._to_dict(appt)

    def get(self, appointment_id: str) -> dict:
        with SessionLocal() as db:
            a = db.query(Appointment).filter(Appointment.id == appointment_id).first()
            if not a:
                raise NotFoundError(f"Appointment '{appointment_id}' not found")
            return self._to_dict(a)

    def reschedule(self, appointment_id: str, new_slot_id: str) -> dict:
        with SessionLocal() as db:
            appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
            if not appt:
                raise NotFoundError(f"Appointment '{appointment_id}' not found")

            new_slot = (
                db.query(Slot)
                .filter(Slot.id == new_slot_id)
                .with_for_update()
                .first()
            )
            if not new_slot:
                raise NotFoundError(f"Slot '{new_slot_id}' not found")
            if new_slot.booked:
                raise ConflictError(f"Slot '{new_slot_id}' is already booked")

            old_slot = db.query(Slot).filter(Slot.id == appt.slot_id).first()
            if old_slot:
                old_slot.booked = False

            new_slot.booked = True
            appt.slot_id = new_slot_id
            db.commit()
            db.refresh(appt)
            return self._to_dict(appt)

    def cancel(self, appointment_id: str) -> dict:
        with SessionLocal() as db:
            a = db.query(Appointment).filter(Appointment.id == appointment_id).first()
            if not a:
                raise NotFoundError(f"Appointment '{appointment_id}' not found")
            slot = db.query(Slot).filter(Slot.id == a.slot_id).first()
            if slot:
                slot.booked = False
            db.delete(a)
            db.commit()
            return {"status": "cancelled", "id": appointment_id}

    @staticmethod
    def _to_dict(a: Appointment) -> dict:
        return {
            "id": a.id,
            "doctor_id": a.doctor_id,
            "slot_id": a.slot_id,
            "patient_phone": a.patient_phone,
            "status": a.status,
        }
    