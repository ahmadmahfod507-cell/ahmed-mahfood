TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_available_slots",
            "description": "Get available appointment slots for a doctor",
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "string"},
                },
                "required": ["doctor_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_slot",
            "description": "Book an appointment slot for a patient",
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "string"},
                    "slot_id": {"type": "string"},
                    "patient_phone": {"type": "string"},
                },
                "required": ["doctor_id", "slot_id", "patient_phone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_all_doctors",
            "description": "List all doctors and their specialties",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]