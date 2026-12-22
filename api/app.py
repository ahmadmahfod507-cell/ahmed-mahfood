from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from api.errors import AppError, app_error_handler
from api.routes.chat import router as chat_router
from api.routes.doctors import router as doctors_router
from api.routes.slots import router as slots_router
from api.routes.appointments import router as appointments_router
from api.routes.documents import router as documents_router
from api.routes.search import router as search_router

app = FastAPI(title="Nile Family Clinic API")

app.add_exception_handler(AppError, app_error_handler)

app.include_router(chat_router)
app.include_router(doctors_router)
app.include_router(slots_router)
app.include_router(appointments_router)
app.include_router(documents_router)
app.include_router(search_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/ui", response_class=HTMLResponse)
def ui() -> str:
    return Path("static/chat.html").read_text(encoding="utf-8")