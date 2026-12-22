from repositories.doctors import list_doctors
from repositories.slots import list_slots
from services.booking import BookingService

booking = BookingService()


def get_available_slots(doctor_id: str) -> list[dict]:
    slots = list_slots(doctor_id)
    return [s for s in slots if not s["booked"]]


def book_slot(doctor_id: str, slot_id: str, patient_phone: str) -> dict:
    return booking.book(doctor_id, slot_id, patient_phone)


def list_all_doctors() -> list[dict]:
    return list_doctors()