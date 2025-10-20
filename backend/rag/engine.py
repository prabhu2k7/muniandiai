\
import os
import json
import uuid
import faiss
import numpy as np
import fitz  # PyMuPDF
from typing import List, Dict, Optional
from openai import OpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

STORAGE_DIR = os.path.join(os.path.dirname(__file__), "..", "storage")
INDEX_PATH = os.path.join(STORAGE_DIR, "index.faiss")
TEXTS_PATH = os.path.join(STORAGE_DIR, "texts.jsonl")
DOCS_PATH = os.path.join(STORAGE_DIR, "docs.json")

def ensure_storage():
    os.makedirs(STORAGE_DIR, exist_ok=True)

def load_text_from_pdf(path: str) -> str:
    doc = fitz.open(path)
    text = []
    for page in doc:
        text.append(page.get_text())
    doc.close()
    return "\n".join(text)

def load_text_from_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

class RagStore:
    def __init__(self, embed_model: str):
        ensure_storage()
        self.embed_model = embed_model
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.texts: List[str] = []
        self.meta: List[Dict] = []  # per-chunk metadata
        self.index: Optional[faiss.IndexFlatL2] = None
        self.dim: Optional[int] = None

        # load persisted if exists
        if os.path.exists(TEXTS_PATH) and os.path.exists(INDEX_PATH):
            self._load_persisted()

    def _load_persisted(self):
        # Load texts & meta
        self.texts = []
        self.meta = []
        with open(TEXTS_PATH, "r", encoding="utf-8") as f:
            for line in f:
                obj = json.loads(line)
                self.texts.append(obj["text"])
                self.meta.append(obj["meta"])
        # Load FAISS
        self.index = faiss.read_index(INDEX_PATH)
        # Try to infer dimension by embedding a short string (safe)
        # But we can store meta with dim; for simplicity we embed once:
        emb = self._embed(["dim probe"])[0]
        self.dim = len(emb)

    def _persist_append(self, chunks: List[str], metas: List[Dict], vectors: np.ndarray):
        # Append to jsonl
        with open(TEXTS_PATH, "a", encoding="utf-8") as f:
            for t, m in zip(chunks, metas):
                f.write(json.dumps({"text": t, "meta": m}, ensure_ascii=False) + "\n")
        # Write faiss index
        faiss.write_index(self.index, INDEX_PATH)

    def _embed(self, texts: List[str]) -> List[np.ndarray]:
        resp = self.client.embeddings.create(
            model=self.embed_model,
            input=texts
        )
        return [np.array(d.embedding, dtype="float32") for d in resp.data]

    def _chunk(self, text: str) -> List[str]:
        splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
        return splitter.split_text(text)

    def index_document(self, file_path: str, source_name: str) -> Dict:
        # load text
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            text = load_text_from_pdf(file_path)
        elif ext in [".txt", ".md", ".log"]:
            text = load_text_from_txt(file_path)
        else:
            raise ValueError("Unsupported file type. Use PDF or TXT.")

        chunks = self._chunk(text)
        if not chunks:
            raise ValueError("No text extracted from the file.")

        vecs = self._embed(chunks)
        mat = np.vstack(vecs)
        d = mat.shape[1]
        if self.index is None:
            self.dim = d
            self.index = faiss.IndexFlatL2(d)
        elif d != self.dim:
            raise RuntimeError(f"Embedding dimension changed (got {d}, expected {self.dim}).")

        self.index.add(mat)
        # prepare metas
        doc_id = str(uuid.uuid4())
        metas = [{"doc_id": doc_id, "source": source_name, "chunk_id": i} for i in range(len(chunks))]
        # extend in-memory
        self.texts.extend(chunks)
        self.meta.extend(metas)
        # persist
        self._persist_append(chunks, metas, mat)

        # also track doc list
        docs = self._load_docs()
        docs.append({"doc_id": doc_id, "source": source_name, "chunks": len(chunks)})
        self._save_docs(docs)

        return {"doc_id": doc_id, "chunks": len(chunks), "source": source_name}

    def _load_docs(self) -> List[Dict]:
        if not os.path.exists(DOCS_PATH):
            return []
        with open(DOCS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_docs(self, docs: List[Dict]):
        with open(DOCS_PATH, "w", encoding="utf-8") as f:
            json.dump(docs, f, ensure_ascii=False, indent=2)

    def list_docs(self) -> List[Dict]:
        return self._load_docs()

    def clear(self):
        # reset memory and delete files
        self.texts = []
        self.meta = []
        self.index = None
        self.dim = None
        for p in [TEXTS_PATH, INDEX_PATH, DOCS_PATH]:
            if os.path.exists(p):
                os.remove(p)

    def retrieve(self, question: str, k: int = 4) -> List[Dict]:
        if self.index is None or not self.texts:
            return []
        q_vec = self._embed([question])[0].reshape(1, -1)
        D, I = self.index.search(q_vec, k)
        results = []
        for idx, dist in zip(I[0], D[0]):
            if idx == -1: 
                continue
            results.append({
                "text": self.texts[idx],
                "meta": self.meta[idx],
                "score": float(dist)
            })
        return results
