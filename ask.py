import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

clinic_info = Path("clinic_info.md").read_text(encoding="utf-8")

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
)

response = client.chat.completions.create(
    model=os.getenv("LLM_MODEL"),
    messages=[
        {
            "role": "system",
            "content": (
                "You are a helpful assistant for Nile Family Clinic. "
                "Answer ONLY using the information below. "
                "If the answer is not in the information, say 'I don't know'.\n\n"
                f"{clinic_info}"
            ),
        },
        {"role": "user", "content": "What are Nile Family Clinic's opening hours and the consultation price?"},
    ],
)

print(response.choices[0].message.content)