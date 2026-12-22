from pathlib import Path
from core.config import settings


def build_system_prompt() -> str:
    clinic_info = Path(settings.clinic_info_path).read_text(encoding="utf-8")

    return (
        "You are a helpful assistant for Nile Family Clinic.\n"
        "Answer ONLY using the information below.\n"
        "If the answer is not in the information, say 'I don't know'.\n\n"
        f"{clinic_info}"
    )
