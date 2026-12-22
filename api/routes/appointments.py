from fastapi import APIRouter, Header
from pydantic import BaseModel
from services.booking import BookingService
from api.errors import UnavailableError

router = APIRouter()
booking = BookingService()


class AppointmentRequest(BaseModel):
    doctor_id: str
    slot_id: str


class AppointmentResponse(BaseModel):
    id: str
    doctor_id: str
    slot_id: str
    patient_phone: str
    status: str


class RescheduleRequest(BaseModel):
    new_slot_id: str


@router.post("/appointments", response_model=AppointmentResponse)
def create(
    request: AppointmentRequest,
    x_patient_phone: str | None = Header(default=None, alias="X-Patient-Phone"),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> AppointmentResponse:
    if not x_patient_phone:
        raise UnavailableError("X-Patient-Phone header is required")
    appt = booking.book(
        request.doctor_id,
        request.slot_id,
        x_patient_phone,
        idempotency_key=idempotency_key,
    )
    return AppointmentResponse(**appt)


@router.get("/appointments/{appointment_id}")
def get(appointment_id: str) -> dict:
    return booking.get(appointment_id)


@router.put("/appointments/{appointment_id}")
def reschedule(appointment_id: str, request: RescheduleRequest) -> dict:
    return booking.reschedule(appointment_id, request.new_slot_id)


@router.delete("/appointments/{appointment_id}")
def cancel(appointment_id: str) -> dict:
    return booking.cancel(appointment_id)
