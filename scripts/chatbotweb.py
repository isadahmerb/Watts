import uuid
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from chatbot import responder

app = FastAPI()

SESSOES: dict[str, dict] = {}


class Entrada(BaseModel):
    message: str
    session_id: str | None = None


@app.post("/chat")
def chat(e: Entrada):
    sid = e.session_id or str(uuid.uuid4())
    sessao = SESSOES.setdefault(sid, {"ultima": None})

    r = responder(e.message, sessao["ultima"], usar_contexto=True)

    # só guarda perguntas que o bot entendeu
    if r["decisao"] != "fallback":
        sessao["ultima"] = e.message

    return {"response": r["resposta"], "session_id": sid}


# SEMPRE por último, senão o mount engole o /chat
FRONT = Path(__file__).resolve().parent.parent / "frontend" / "watts"
app.mount("/", StaticFiles(directory=FRONT, html=True), name="front")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)