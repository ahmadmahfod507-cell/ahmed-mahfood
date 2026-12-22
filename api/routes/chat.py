from fastapi import APIRouter, Header
from pydantic import BaseModel, Field
from services.agent import Agent
from api.errors import UnavailableError

router = APIRouter()
agent = Agent()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    reply: str
    sources: list[str]


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    x_patient_phone: str | None = Header(default=None, alias="X-Patient-Phone"),
) -> ChatResponse:
    if not x_patient_phone:
        raise UnavailableError("X-Patient-Phone header is required")

    try:
        result = agent.run(request.message, patient_phone=x_patient_phone)
    except Exception as exc:
        raise UnavailableError(f"LLM error: {exc}") from exc

    return ChatResponse(reply=result["reply"], sources=result["sources"])