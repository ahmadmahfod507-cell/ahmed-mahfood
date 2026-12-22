import json
import structlog
from providers.llm import LLMProvider
from core.database import SessionLocal
from core.models import Chunk
from core.embeddings import embed
from services.tools import get_available_slots, book_slot, list_all_doctors
from services.answer_tools import TOOLS

log = structlog.get_logger()


class Agent:
    def __init__(self, llm: LLMProvider | None = None) -> None:
        self._llm = llm or LLMProvider()

    def _search(self, question: str, limit: int = 5) -> list[dict]:
        query_vec = embed(question)
        with SessionLocal() as db:
            chunks = (
                db.query(Chunk)
                .filter(Chunk.embedding.isnot(None))
                .order_by(Chunk.embedding.cosine_distance(query_vec))
                .limit(limit)
                .all()
            )
            return [{"text": c.text, "section": c.section} for c in chunks]

    def _execute_tool(self, name: str, args: dict) -> str:
        try:
            if name == "get_available_slots":
                return json.dumps(get_available_slots(args["doctor_id"]))
            if name == "book_slot":
                return json.dumps(book_slot(args["doctor_id"], args["slot_id"], args["patient_phone"]))
            if name == "list_all_doctors":
                return json.dumps(list_all_doctors())
            return json.dumps({"error": f"Unknown tool: {name}"})
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def run(self, question: str, patient_phone: str = "") -> dict:
        chunks = self._search(question)
        context = "\n\n".join(f"[{c['section']}] {c['text']}" for c in chunks)
        system = (
            "You are a friendly and helpful assistant for Nile Family Clinic.\n"
            "- For general knowledge questions (like 'how many days in a year', 'what is malaria', etc.), answer them normally and accurately.\n"
            "- For general greetings, respond warmly.\n"
            "- For questions about the clinic (doctors, opening hours, prices, insurance, address, services), "
            "use ONLY the clinic context below and do not make anything up.\n"
            "- For booking appointments or checking available slots, use the tools.\n"
            "- If the question is about the clinic but the answer is not in the context, say 'I don't know'.\n\n"
            f"Patient phone (use this for booking): {patient_phone or 'not provided'}\n\n"
            f"Clinic context:\n{context}"
        )

        log.info("agent_started", question_len=len(question))
        result = self._llm.ask_with_tools(system, question, TOOLS)
        sources = list({c["section"] for c in chunks if c["section"]})

        if "tool_calls" in result:
            responses = []
            for tool_call in result["tool_calls"]:
                name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                if name == "book_slot" and patient_phone:
                    args["patient_phone"] = patient_phone
                responses.append(self._execute_tool(name, args))

            final = self._llm.ask(
                system=system,
                user=(
                    f"Tool results: {responses}. "
                    f"Now answer the user's question using these results: {question}. "
                    f"Do not just say you will check; provide the actual answer from the tool results."
                ),
            )
            log.info("agent_done", tool_calls=len(result["tool_calls"]))
            return {"reply": final, "sources": sources}

        log.info("agent_done", tool_calls=0)
        return {"reply": result["content"], "sources": sources}