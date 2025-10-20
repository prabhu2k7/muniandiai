\
import os
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
from rag.engine import RagStore

load_dotenv()

APP_NAME = "Muniandiai"
EMBED_MODEL = os.getenv("RAG_EMBED_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("RAG_CHAT_MODEL", "gpt-4o-mini")

app = FastAPI(title=APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = RagStore(embed_model=EMBED_MODEL)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class AskPayload(BaseModel):
    question: str
    k: Optional[int] = 4
    temperature: Optional[float] = 0.2

@app.get("/health")
def health():
    return {"status": "ok", "name": APP_NAME}

@app.get("/list")
def list_docs():
    return {"documents": store.list_docs()}

@app.post("/clear")
def clear():
    store.clear()
    return {"message": "Index cleared."}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    # save to storage/uploads
    uploads_dir = os.path.join(os.path.dirname(__file__), "storage", "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    dst_path = os.path.join(uploads_dir, file.filename)
    with open(dst_path, "wb") as f:
        f.write(await file.read())

    info = store.index_document(dst_path, source_name=file.filename)
    return {"message": "Indexed successfully", **info}

@app.post("/ask")
def ask(payload: AskPayload):
    q = payload.question.strip()
    if not q:
        return {"answer": "Question is empty."}

    contexts = store.retrieve(q, k=payload.k or 4)
    context_text = "\n\n".join([f"[{c['meta']['source']}#{c['meta']['chunk_id']}]\n{c['text']}" for c in contexts]) or "No context available."
    prompt = f"""You are Muniandiai, a helpful assistant that answers using ONLY the provided context.
Cite sources in square brackets like [filename#chunk] when relevant.
If the answer is not in the context, say you don't have enough information.

Context:
{context_text}

User question: {q}
Final answer:"""

    chat = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=payload.temperature or 0.2
    )
    answer = chat.choices[0].message.content
    return {"answer": answer, "sources": [c["meta"] for c in contexts]}
