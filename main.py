from pathlib import Path
from core.logging import setup_logging
from services.answer import AnswerService


def main() -> None:
    setup_logging()
    service = AnswerService()

    print("Nile Family Clinic — ask a question (type 'exit' to quit)\n")
    while True:
        question = input("You: ").strip()
        if not question or question.lower() in {"exit", "quit"}:
            break
        answer = service.answer(question)
        Path("answer.txt").write_text(answer, encoding="utf-8")
        print(f"\nAssistant: {answer}\n")


if __name__ == "__main__":
    main()
    