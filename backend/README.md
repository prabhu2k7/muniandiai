# Muniandiai Backend (FastAPI + FAISS)

## Quickstart
```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # put your OPENAI_API_KEY
uvicorn main:app --reload --port 8000
```
API runs at http://localhost:8000, interactive docs at http://localhost:8000/docs

## Endpoints
- `POST /upload` -> multipart file upload (PDF/TXT). Indexes into FAISS.
- `POST /ask` -> `{ "question": "..." }` returns `{ "answer": "..." }`
- `GET /list` -> returns list of indexed documents/chunk counts
- `POST /clear` -> clears index
- `GET /health` -> health check
