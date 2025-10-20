# Muniandiai — Custom RAG (Documind-like)

End-to-end Retrieval-Augmented Generation app:
- **Backend:** FastAPI + FAISS + OpenAI
- **Frontend:** React (Vite) chat UI + file upload
- **Embeddings:** `text-embedding-3-small`
- **LLM:** `gpt-4o-mini`

## Run Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # add your OPENAI_API_KEY
uvicorn main:app --reload --port 8000
```

## Run Frontend
```bash
cd frontend
npm install
npm run dev   # opens http://localhost:5173
```

## Use
1. Go to the frontend (http://localhost:5173)
2. Upload a PDF or TXT
3. Ask questions — answers are grounded to your documents with source tags like `[file#chunk]`

## Notes
- Index persists under `backend/storage/` (FAISS + texts.jsonl). Use **/clear** to reset.
- You can change models via `.env`:
  - `RAG_EMBED_MODEL=text-embedding-3-small`
  - `RAG_CHAT_MODEL=gpt-4o-mini`
