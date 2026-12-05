from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import BaseModel
import json
from fastapi.responses import StreamingResponse

load_dotenv()

client = Anthropic()

model = "claude-sonnet-5-5"

system_prompt = """Ты карьеерный ассистент разработчика. Помогаешь искать работу в IT сфере:
разбирать ваканнсии, готовиться к собеседованию, писать сопроводительные письма.
Пиши по русски, коротко и по делу"""

app = FastAPI()

class ChatRequest(BaseModel):
    messages: list[dict]


def event(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.post("/api/chat")
def chat(req: ChatRequest):
    def generate():
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            system=system_prompt,
            messages=req.messages,
        )

        text = "".join(block.text for block in response.content if block.type == "text")
        yield event({"type": "text", "text": text})
        yield event({"type": "done"})

    return StreamingResponse(generate(), media_type="text/event-stream")

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="website")