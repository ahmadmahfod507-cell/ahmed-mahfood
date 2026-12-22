from openai import OpenAI, OpenAIError
from core.config import settings


class LLMError(Exception):
    """Raised when the LLM provider fails."""


class LLMProvider:
    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.llm_api_key.get_secret_value(),
            base_url=settings.llm_base_url,
        )
        self._model = settings.llm_model

    def ask(self, system: str, user: str) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            return response.choices[0].message.content or ""
        except OpenAIError as exc:
            raise LLMError(f"LLM call failed: {exc}") from exc

    def ask_with_tools(self, system: str, user: str, tools: list[dict]) -> dict:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                tools=tools,
            )
            message = response.choices[0].message
            if message.tool_calls:
                return {"tool_calls": message.tool_calls}
            return {"content": message.content or ""}
        except OpenAIError as exc:
            raise LLMError(f"LLM call failed: {exc}") from exc